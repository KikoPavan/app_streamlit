# Salve este código como: converter_em_massa.py

import glob
import os

from PyPDF2 import PdfReader

# --- Configuração ---
PASTA_ENTRADA = "entrada"
PASTA_SAIDA = "saida_convertidos_txt"
# --------------------


def converte_pdf_para_txt(caminho_pdf, caminho_destino):
    """Lê um arquivo PDF e salva seu conteúdo como um arquivo .txt."""
    try:
        leitor_pdf = PdfReader(caminho_pdf)
        texto = ""
        for pagina in leitor_pdf.pages:
            texto += pagina.extract_text() or ""

        # Evita criar arquivos vazios se o PDF não tiver texto extraível
        if not texto.strip():
            print(
                f"  -> Aviso: Nenhum texto extraível encontrado em {os.path.basename(caminho_pdf)}"
            )
            return

        nome_base_arquivo = os.path.splitext(os.path.basename(caminho_pdf))[0]
        nome_arquivo_txt = f"{nome_base_arquivo}.txt"
        caminho_arquivo_txt = os.path.join(caminho_destino, nome_arquivo_txt)

        with open(caminho_arquivo_txt, "w", encoding="utf-8") as f:
            f.write(texto)

        print(f"  -> Salvo como: {nome_arquivo_txt}")

    except Exception as e:
        print(f"  -> ERRO ao processar {os.path.basename(caminho_pdf)}: {e}")


def main():
    """Função principal para orquestrar a conversão em massa."""
    print("--- Iniciando Conversor de PDF para TXT em Massa ---")

    # Cria a pasta de saída se ela não existir
    os.makedirs(PASTA_SAIDA, exist_ok=True)

    # Encontra todos os arquivos .pdf na pasta de entrada
    arquivos_pdf = glob.glob(os.path.join(PASTA_ENTRADA, "*.pdf"))

    if not arquivos_pdf:
        print(f"\nNenhum arquivo PDF encontrado na pasta '{PASTA_ENTRADA}'.")
        print(
            "Por favor, adicione os arquivos que deseja converter e execute novamente."
        )
        return

    print(f"\nEncontrados {len(arquivos_pdf)} arquivos PDF para processar...")

    for caminho_pdf in arquivos_pdf:
        print(f"\nProcessando: {os.path.basename(caminho_pdf)}...")
        converte_pdf_para_txt(caminho_pdf, PASTA_SAIDA)

    print("\n--- Processo Concluído! ---")
    print(f"Verifique os arquivos convertidos na pasta '{PASTA_SAIDA}'.")


if __name__ == "__main__":
    main()
