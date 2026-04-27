import gradio as gr
import easyocr
import google.generativeai as genai
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import requests
import os
import textwrap
from dotenv import load_dotenv

load_dotenv()

# Inicializa EasyOCR (japonês, coreano, inglês, chinês simplificado)
print("⏳ Carregando modelo OCR...")
reader = easyocr.Reader(['ja', 'ko', 'en', 'ch_sim'], gpu=False)
print("✅ OCR pronto!")


def get_gemini_model(api_key: str):
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-1.5-flash")


def translate_batch(texts: list[str], model) -> list[str]:
    """Traduz uma lista de textos para português de uma vez só."""
    if not texts:
        return []

    numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(texts))
    prompt = f"""Você é um tradutor especializado em manga e manhwa.
Traduza os textos abaixo para o português brasileiro.
Preserve o estilo: gritos em MAIÚSCULA, reticências (...), onomatopeias adaptadas.
Retorne SOMENTE as traduções numeradas, sem explicações.

{numbered}"""

    response = model.generate_content(prompt)
    lines = [l.strip() for l in response.text.strip().split("\n") if l.strip()]

    translations = []
    for line in lines:
        # Remove numeração "1. " se presente
        if line and line[0].isdigit() and len(line) > 2 and line[1] in ".):":
            line = line.split(None, 1)[1] if " " in line else line[2:]
        translations.append(line.strip())

    # Garante que o número de traduções bate com o de originais
    while len(translations) < len(texts):
        translations.append("[tradução indisponível]")

    return translations[:len(texts)]


def get_font(size: int) -> ImageFont.FreeTypeFont:
    """Tenta carregar uma fonte do sistema ou usa a padrão."""
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",  # macOS
        "C:/Windows/Fonts/arial.ttf",            # Windows
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_translated_text(draw: ImageDraw.Draw, box: list, text: str, img_size: tuple):
    """Apaga o texto original e escreve a tradução no mesmo lugar."""
    xs = [p[0] for p in box]
    ys = [p[1] for p in box]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))

    w = max(x1 - x0, 1)
    h = max(y1 - y0, 1)

    # Fundo branco sobre o texto original
    padding = 3
    draw.rectangle([x0 - padding, y0 - padding, x1 + padding, y1 + padding], fill="white")

    # Borda preta fina ao redor do box para manter a identidade visual
    draw.rectangle([x0 - padding, y0 - padding, x1 + padding, y1 + padding],
                   outline="black", width=1)

    # Calcula tamanho de fonte que caiba no box
    font_size = max(8, int(h * 0.75))
    font = get_font(font_size)

    # Quebra o texto se necessário
    avg_char_width = font_size * 0.55
    chars_per_line = max(1, int(w / avg_char_width))
    lines = textwrap.wrap(text, width=chars_per_line) or [text]

    # Reduz fonte se o texto não couber verticalmente
    while font_size > 7 and len(lines) * font_size > h + 10:
        font_size -= 1
        font = get_font(font_size)
        chars_per_line = max(1, int(w / (font_size * 0.55)))
        lines = textwrap.wrap(text, width=chars_per_line) or [text]

    # Centraliza verticalmente
    total_h = len(lines) * (font_size + 2)
    y_start = y0 + max(0, (h - total_h) // 2)

    for i, line in enumerate(lines):
        # Sombra para legibilidade
        draw.text((x0 + 1, y_start + i * (font_size + 2) + 1), line, fill="white", font=font)
        draw.text((x0, y_start + i * (font_size + 2)), line, fill="black", font=font)


def download_image_from_url(url: str) -> Image.Image:
    """Baixa uma imagem a partir de uma URL."""
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    from io import BytesIO
    return Image.open(BytesIO(resp.content)).convert("RGB")


def process(image: Image.Image | None, url: str, api_key: str) -> tuple:
    """Pipeline principal: OCR → Tradução → Edição da imagem."""

    if not api_key or len(api_key) < 10:
        return None, "❌ **Erro:** Insira sua chave da API Gemini."

    # Carrega imagem
    if url and url.strip():
        try:
            image = download_image_from_url(url.strip())
        except Exception as e:
            return None, f"❌ **Erro ao baixar imagem:** {e}"
    elif image is None:
        return None, "❌ **Erro:** Envie uma imagem ou cole uma URL."

    # Garante RGB
    image = image.convert("RGB")
    img_np = np.array(image)

    # OCR
    print("🔍 Executando OCR...")
    results = reader.readtext(img_np, detail=1, paragraph=False)

    if not results:
        return image, "⚠️ Nenhum texto encontrado na imagem."

    boxes = [r[0] for r in results]
    texts = [r[1] for r in results]
    confidences = [r[2] for r in results]

    # Filtra textos com confiança baixa
    filtered = [(b, t, c) for b, t, c in zip(boxes, texts, confidences) if c > 0.3 and len(t.strip()) > 0]
    if not filtered:
        return image, "⚠️ Nenhum texto com confiança suficiente encontrado."

    boxes, texts, confidences = zip(*filtered)

    # Tradução via Gemini
    print(f"🌐 Traduzindo {len(texts)} trechos...")
    model = get_gemini_model(api_key)
    translations = translate_batch(list(texts), model)

    # Edita a imagem
    edited = image.copy()
    draw = ImageDraw.Draw(edited)
    for box, translated in zip(boxes, translations):
        draw_translated_text(draw, box, translated, image.size)

    # Monta resumo
    lines = ["## 📝 Traduções\n"]
    for orig, trans, conf in zip(texts, translations, confidences):
        lines.append(f"**Original:** `{orig}`  \n**PT-BR:** {trans}  \n*confiança OCR: {conf:.0%}*\n")
    summary = "\n".join(lines)

    print("✅ Concluído!")
    return edited, summary


# ─── Interface Gradio ────────────────────────────────────────────────────────

with gr.Blocks(
    title="🈯 Manga Translator PT-BR",
    theme=gr.themes.Base(primary_hue="red", neutral_hue="slate"),
    css="""
    .container { max-width: 1100px; margin: auto; }
    .title { text-align: center; margin-bottom: 1rem; }
    """
) as app:

    gr.Markdown("""
    # 🈯 Manga Translator PT-BR
    **Tradução automática de Manga e Manhwa para português usando IA**
    """, elem_classes="title")

    with gr.Row():
        api_key_input = gr.Textbox(
            label="🔑 Gemini API Key",
            type="password",
            placeholder="Cole sua chave aqui (AIza...)",
            scale=2
        )

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 📤 Entrada")
            input_image = gr.Image(label="Upload de imagem", type="pil", height=400)
            url_input = gr.Textbox(
                label="🌐 Ou cole uma URL de imagem",
                placeholder="https://exemplo.com/pagina-manga.jpg"
            )
            translate_btn = gr.Button("🚀 Traduzir!", variant="primary", size="lg")

        with gr.Column(scale=1):
            gr.Markdown("### ✅ Resultado")
            output_image = gr.Image(label="Imagem traduzida", height=400)
            output_text = gr.Markdown(label="Textos detectados")

    translate_btn.click(
        fn=process,
        inputs=[input_image, url_input, api_key_input],
        outputs=[output_image, output_text]
    )

    gr.Markdown("""
    ---
    **Idiomas suportados:** Japonês 🇯🇵 · Coreano 🇰🇷 · Chinês 🇨🇳 · Inglês 🇺🇸
    """)

if __name__ == "__main__":
    app.launch(share=False)
