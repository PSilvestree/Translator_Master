# 🈯 Manga Translator PT-BR

Aplicação web para tradução automática de páginas de Manga e Manhwa para português brasileiro usando **OCR multilíngue inteligente** + **IA Generativa (Google Gemini)**.

O sistema detecta texto em japonês, coreano, chinês e inglês, traduz para PT-BR e reescreve automaticamente sobre a imagem original, preservando o layout dos balões.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)
![API](https://img.shields.io/badge/API-Google%20Gemini-red)
![OCR](https://img.shields.io/badge/OCR-EasyOCR-orange)

---

# 🎯 Funcionalidades

* ✅ OCR multilíngue automático (JP/KR/CN/EN)
* ✅ Tradução contextual com Google Gemini
* ✅ Upload local de imagens
* ✅ Processamento via URL
* ✅ Reescrita automática na imagem
* ✅ Ajuste dinâmico de fonte
* ✅ Tratamento automático de rate-limit da API
* ✅ Fallback inteligente entre idiomas OCR
* ✅ Interface web com Gradio
* ✅ Resumo detalhado das traduções

---

# 🛠️ Tecnologias Utilizadas

| Tecnologia              | Finalidade                |
| ----------------------- | ------------------------- |
| Python 3.10+            | Base do projeto           |
| Gradio                  | Interface Web             |
| EasyOCR                 | OCR Multilíngue           |
| Google Gemini 2.5 Flash | Tradução                  |
| Pillow                  | Manipulação de imagem     |
| NumPy                   | Conversão e processamento |
| Requests                | Download de imagens       |
| python-dotenv           | Configuração de ambiente  |

---

# 📦 Instalação

## Clonar projeto

```bash
git clone https://github.com/PSilvestree/manga-translator.git

cd manga-translator
```

## Criar ambiente virtual

Linux/macOS:

```bash
python -m venv venv
source venv/bin/activate
```

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

## Instalar dependências

```bash
pip install -r requirements.txt
```

---

# requirements.txt

```txt
gradio
easyocr
google-generativeai
pillow
numpy
requests
python-dotenv
```

---

# ⚙️ Configuração

Criar `.env`

```env
GEMINI_API_KEY=sua-chave-aqui
```

Obter chave Gemini em:

[https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

---

# 🚀 Execução

Rodar aplicação:

```bash
python app.py
```

Acesse:

```txt
http://127.0.0.1:7860
```

---

# 📂 Estrutura do Projeto

```txt
manga-translator/
│
├── app.py
├── requirements.txt
├── .env
├── README.md
└── examples/
```

---

# 🔍 Pipeline de Processamento

```text
Imagem (Upload ou URL)
        ↓
Download (se URL)
        ↓
Conversão para RGB
        ↓
OCR Inteligente (JP → KR → CN)
        ↓
Filtragem por confiança
        ↓
Tradução em lote (Gemini)
        ↓
Limpeza da área original
        ↓
Inserção do texto traduzido
        ↓
Resultado final
```

---

# 🧠 Funcionamento do OCR

O sistema utiliza múltiplos leitores separados:

## Japonês

```python
reader_jp = easyocr.Reader(['ja', 'en'], gpu=False)
```

## Coreano

```python
reader_kr = easyocr.Reader(['ko', 'en'], gpu=False)
```

## Chinês

```python
reader_cn = easyocr.Reader(['ch_sim', 'en'], gpu=False)
```

O algoritmo tenta:

1. Japonês
2. Coreano
3. Chinês

E retorna o primeiro que detectar texto.

---

# 🌐 Tradução com Gemini

Modelo utilizado:

```python
gemini-2.5-flash
```

Prompt aplicado:

```text
Você é um tradutor especializado em manga e manhwa.
Traduza para português brasileiro.
Preserve:
- Gritos
- Onomatopeias
- Reticências
```

---

# 🖼️ Edição da Imagem

A função `draw_translated_text()`:

### Faz:

* remove texto original
* cria fundo branco
* cria borda preta
* ajusta fonte dinamicamente
* quebra linhas automaticamente
* centraliza verticalmente
* adiciona sombra

---

# 📌 Melhorias em relação ao código original

## 1. OCR separado por idioma

### Antes:

```python
reader = easyocr.Reader(['ja', 'ko', 'en', 'ch_sim'])
```

Problema:

* conflitos de reconhecimento
* falsos positivos
* menor precisão

### Agora:

```python
reader_jp
reader_kr
reader_cn
```

Benefícios:

* maior precisão
* melhor fallback
* menos ruído

---

## 2. Upgrade do Gemini

### Antes:

```python
gemini-1.5-flash
```

### Agora:

```python
gemini-2.5-flash
```

Melhorias:

* contexto melhor
* tradução mais natural
* maior consistência

---

## 3. Tratamento de erro 429

### Antes:

sem retry

### Agora:

retry automático:

```python
for attempt in range(3):
```

Espera:

```python
time.sleep(25)
```

Benefício:

evita falha por rate-limit

---

## 4. Sanitização da API key

### Antes:

```python
genai.configure(api_key=api_key)
```

### Agora:

```python
api_key = api_key.strip()
```

Benefício:

evita erro com espaços extras

---

## 5. Imports otimizados

### Antes:

```python
from io import BytesIO
```

dentro da função

### Agora:

```python
from io import BytesIO
```

global

Benefício:

mais limpo e eficiente

---

## 6. Melhor tratamento de exceções

### Antes:

erro quebrava fluxo

### Agora:

captura:

```python
try:
```

retorna mensagem amigável

---

# 🧪 Exemplo de Uso

## Upload

1. enviar imagem
2. inserir API Key
3. clicar em traduzir

---

## URL

Cole:

```text
https://site.com/imagem.jpg
```

Clique traduzir.

---

# 🐛 Troubleshooting

## OCR não detecta texto

Verifique:

* imagem com boa qualidade
* resolução mínima adequada

---

## Erro API Gemini

Verifique:

* chave válida
* quota disponível

---

## Rate Limit

Sistema aguarda automaticamente:

```text
25 segundos
```

e tenta novamente.

---

# 🔒 Segurança

Adicionar no `.gitignore`

```gitignore
.env
__pycache__/
venv/
```

Nunca subir:

* API Key
* credenciais

---

# 📈 Roadmap

* [ ] suporte batch
* [ ] suporte capítulos completos
* [ ] OCR com GPU
* [ ] detector de balões
* [ ] editor manual
* [ ] export PDF
* [ ] cache de tradução
* [ ] histórico

---

# 📄 Licença

MIT

Uso livre para fins educacionais e pessoais.

---

# 👨‍💻 Autor

**Paulo Silvestre**

GitHub: [https://github.com/PSilvestree](https://github.com/PSilvestree)

LinkedIn: [https://www.linkedin.com/in/paulosilvestree](https://www.linkedin.com/in/paulosilvestree)

---

# 📚 Referências

Google Gemini API
EasyOCR
Gradio
Pillow

---

**Versão:** 2.0.0
**Última atualização:** 27/04/2026
