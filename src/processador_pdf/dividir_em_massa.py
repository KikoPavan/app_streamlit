# Salve este código como: dividir_em_massa.py

import glob
import io
import os
import re
import zipfile

import PyPDF2

# --- Configuração ---
PASTA_ENTRADA = "entrada"
PASTA_SAIDA = "saida_divididos_zip"
REGEX_ID_SUMARIO = re.compile(r"\b([0-9a-f]{7})\b", re.IGNORECASE)
# --------------------


# (As funções auxiliares permanecem as mesmas)
def flatten_outlines(outlines, acc=None):
    if acc is None:
        acc = []
    try:
        for item in outlines:
            if isinstance(item, list):
                flatten_outlines(item, acc)
            else:
                acc.append(item)
    except TypeError:
        acc.append(outlines)
    return acc


def pagina_do_destino(reader: PyPDF2.PdfReader, dest):
    try:
        return reader.get_destination_page_number(dest)
    except Exception:
        try:
            return reader.pages.index(dest.page)
        except Exception:
            return None


# CÓDIGO CORRIGIDO
def extrair_cortes_por_sumario(reader: PyPDF2.PdfReader):
    # A partir da versão 3.0.0 do PyPDF2, usa-se "outline" (sem 's').
    # O antigo "outlines" foi removido e causa o erro que vimos.
    if not reader.outline:  # Verifica se o PDF tem um sumário (outline)
        return []

    cortes = []
    # Acessa diretamente o atributo correto "outline"
    for bm in flatten_outlines(reader.outline):
        titulo = getattr(bm, "title", "")
        m = REGEX_ID_SUMARIO.search(titulo or "")
        if m:
            pag = pagina_do_destino(reader, bm)
            if pag is not None:
                cortes.append((m.group(0), pag))

    vistos = set()
    return [
        (cid, pg)
        for cid, pg in sorted(cortes, key=lambda x: x[1])
        if not (pg in vistos or vistos.add(pg))
    ]


def cortar_em_partes(reader: PyPDF2.PdfReader, cortes):
    total = len(reader.pages)
    saidas = {}
    for i, (id_atual, _) in enumerate(cortes):
        ini_efetivo = 0 if i == 0 else cortes[i][1]
        fim = (cortes[i + 1][1] - 1) if i < len(cortes) - 1 else total - 1
        writer = PyPDF2.PdfWriter()
        for p in range(ini_efetivo, fim + 1):
            writer.add_page(reader.pages[p])
        nome_pdf = f"parte_{i + 1:03d}_{id_atual}.pdf"
        pdf_bytes = io.BytesIO()
        writer.write(pdf_bytes)
        pdf_bytes.seek(0)
        saidas[nome_pdf] = pdf_bytes.read()
    return saidas


def main():
    """Função principal para orquestrar a divisão em massa."""
    print("--- Iniciando Divisor de PDFs por ID em Massa ---")
    os.makedirs(PASTA_SAIDA, exist_ok=True)

    arquivos_pdf = glob.glob(os.path.join(PASTA_ENTRADA, "*.pdf"))

    if not arquivos_pdf:
        print(f"\nNenhum arquivo PDF encontrado na pasta '{PASTA_ENTRADA}'.")
        return

    print(f"\nEncontrados {len(arquivos_pdf)} arquivos PDF para processar...")

    for caminho_pdf in arquivos_pdf:
        nome_base_arquivo = os.path.splitext(os.path.basename(caminho_pdf))[0]
        print(f"\nProcessando: {os.path.basename(caminho_pdf)}...")

        try:
            reader = PyPDF2.PdfReader(caminho_pdf)
            cortes = extrair_cortes_por_sumario(reader)

            if not cortes:
                print(
                    "  -> Aviso: Nenhum ID encontrado no sumário. O arquivo será ignorado."
                )
                continue

            print(f"  -> Encontrados {len(cortes)} IDs. Gerando partes...")
            partes = cortar_em_partes(reader, cortes)

            nome_zip = f"{nome_base_arquivo}.zip"
            caminho_zip = os.path.join(PASTA_SAIDA, nome_zip)

            with zipfile.ZipFile(
                caminho_zip, "w", compression=zipfile.ZIP_DEFLATED
            ) as zipf:
                for nome_parte, dados_parte in partes.items():
                    zipf.writestr(nome_parte, dados_parte)

            print(f"  -> Salvo como: {nome_zip}")

        except Exception as e:
            print(f"  -> ERRO ao processar {os.path.basename(caminho_pdf)}: {e}")

    print("\n--- Processo Concluído! ---")
    print(f"Verifique os arquivos ZIP na pasta '{PASTA_SAIDA}'.")


if __name__ == "__main__":
    main()
