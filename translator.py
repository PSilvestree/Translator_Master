import gradio as gr
import easyocr
import google.generativeai as genai
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import requests
import os
import textwrap
import time
from io import BytesIO
from dotenv import load_dotenv

load_dotenv()

# Inicializa OCR por idioma (evita incompatibilidade do EasyOCR)
print("⏳ Carregando modelos OCR...")
reader_jp = easyocr.Reader(['ja', 'en'], gpu=False)
reader_kr = easyocr.Reader(['ko', 'en'], gpu=False)
reader_cn = easyocr.Reader(['ch_sim', 'en'], gpu=False)
print("✅ OCR pronto!")


def get_gemini_model(api_key: str):
    api_key = api_key.strip()
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.5-flash")


def translate_batch(texts: list[str], model) -> list[str]:
    if not texts:
        return []

    numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(texts))
    prompt = f"""Você é um tradutor especializado em manga e manhwa.
Traduza os textos abaixo para português brasileiro.
Preserve o estilo: gritos em MAIÚSCULA, reticências (...), onomatopeias adaptadas.
Retorne SOMENTE as traduções numeradas, sem explicações.

{numbered}"""

    for attempt in range(3):
        try:
            response = model.generate_content(prompt)
            break
        except Exception as e:
            if "429" in str(e):
                wait_time = 25
                print(f"⏳ Limite da API atingido. Esperando {wait_time}s para tentar novamente...")
                time.sleep(wait_time)
            else:
                raise
    raw_text = getattr(response, "text", "") or ""
    lines = [l.strip() for l in raw_text.split("\n") if l.strip()]

    translations = []
    for line in lines:
        if line and line[0].isdigit() and len(line) > 2 and line[1] in ".):":
            parts = line.split(" ", 1)
            line = parts[1] if len(parts) > 1 else line[2:]
        translations.append(line.strip())

    while len(translations) < len(texts):
        translations.append("[tradução indisponível]")

    return translations[:len(texts)]


def get_font(size: int):
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "C:/Windows/Fonts/arial.ttf",
    ]

    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass

    return ImageFont.load_default()


def draw_translated_text(draw, box, text, img_size):
    xs = [p[0] for p in box]
    ys = [p[1] for p in box]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))

    w = max(x1 - x0, 1)
    h = max(y1 - y0, 1)

    padding = 3
    draw.rectangle([x0 - padding, y0 - padding, x1 + padding, y1 + padding], fill="white")
    draw.rectangle([x0 - padding, y0 - padding, x1 + padding, y1 + padding], outline="black", width=1)

    font_size = max(8, int(h * 0.75))
    font = get_font(font_size)

    avg_char_width = font_size * 0.55
    chars_per_line = max(1, int(w / avg_char_width))
    lines = textwrap.wrap(text, width=chars_per_line) or [text]

    while font_size > 7 and len(lines) * font_size > h + 10:
        font_size -= 1
        font = get_font(font_size)
        chars_per_line = max(1, int(w / (font_size * 0.55)))
        lines = textwrap.wrap(text, width=chars_per_line) or [text]

    total_h = len(lines) * (font_size + 2)
    y_start = y0 + max(0, (h - total_h) // 2)

    for i, line in enumerate(lines):
        draw.text((x0 + 1, y_start + i * (font_size + 2) + 1), line, fill="white", font=font)
        draw.text((x0, y_start + i * (font_size + 2)), line, fill="black", font=font)


def download_image_from_url(url: str):
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, headers=headers, timeout=15)
    resp.raise_for_status()
    return Image.open(BytesIO(resp.content)).convert("RGB")


def detect_text(img_np):
    # tenta japonês > coreano > chinês
    for reader in [reader_jp, reader_kr, reader_cn]:
        results = reader.readtext(img_np)
        if results:
            return results
    return []


def process(image, url, api_key):
    if not api_key or len(api_key.strip()) < 10:
        return None, "❌ Erro: Insira sua chave da API Gemini."

    if url and url.strip():
        try:
            image = download_image_from_url(url.strip())
        except Exception as e:
            return None, f"❌ Erro ao baixar imagem: {e}"
    elif image is None:
        return None, "❌ Erro: envie uma imagem ou URL."

    image = image.convert("RGB")
    img_np = np.array(image)

    print("🔍 Executando OCR...")
    results = detect_text(img_np)

    if not results:
        return image, "⚠️ Nenhum texto encontrado na imagem."

    filtered = [(b, t, c) for b, t, c in results if c > 0.3 and t.strip()]
    if not filtered:
        return image, "⚠️ Nenhum texto com confiança suficiente encontrado."

    boxes, texts, confidences = zip(*filtered)

    print(f"🌐 Traduzindo {len(texts)} trechos...")
    try:
        model = get_gemini_model(api_key)
        translations = translate_batch(list(texts), model)
    except Exception as e:
        return image, f"❌ Erro na API Gemini: {e}"

    edited = image.copy()
    draw = ImageDraw.Draw(edited)

    for box, translated in zip(boxes, translations):
        draw_translated_text(draw, box, translated, image.size)

    lines = ["## 📝 Traduções\n"]
    for orig, trans, conf in zip(texts, translations, confidences):
        lines.append(
            f"**Original:** `{orig}`  \n**PT-BR:** {trans}  \n*confiança OCR: {conf:.0%}*\n"
        )

    return edited, "\n".join(lines)


with gr.Blocks(
    title="🈯 Manga Translator PT-BR",
    theme=gr.themes.Base(primary_hue="red", neutral_hue="slate"),
) as app:

    gr.Markdown("""
# 🈯 Manga Translator PT-BR
**Tradução automática de Manga e Manhwa para português usando IA**
""")

    api_key_input = gr.Textbox(
        label="🔑 Gemini API Key",
        type="password",
        placeholder="Cole sua chave aqui (AIza...)"
    )

    with gr.Row():
        with gr.Column():
            input_image = gr.Image(label="Upload de imagem", type="pil")
            url_input = gr.Textbox(label="🌐 URL da imagem")
            translate_btn = gr.Button("🚀 Traduzir!")

        with gr.Column():
            output_image = gr.Image(label="Imagem traduzida")
            output_text = gr.Markdown()

    translate_btn.click(
        fn=process,
        inputs=[input_image, url_input, api_key_input],
        outputs=[output_image, output_text]
    )

if __name__ == "__main__":
    app.launch(share=False)
