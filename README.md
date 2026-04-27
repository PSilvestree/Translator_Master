# 🈯 Manga Translator PT-BR

Aplicação web para tradução automática de páginas de Manga e Manhwa para português brasileiro usando **OCR avançado** + **IA Generativa (Google Gemini)**. Combina visão computacional, processamento de imagem e linguagem natural para oferecer tradução rápida e precisa.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)
![API](https://img.shields.io/badge/API-Google%20Gemini-red)
![OCR](https://img.shields.io/badge/OCR-EasyOCR-orange)

---

## 🎯 Funcionalidades

- ✅ **OCR Multilíngue Avançado** - Suporta japonês, coreano, chinês, inglês
- ✅ **Tradução com IA Generativa** - Google Gemini 1.5 Flash
- ✅ **Edição Visual de Imagem** - Remove texto original e insere tradução
- ✅ **Upload e URL** - Importa de arquivo local ou link direto
- ✅ **Interface Web Intuitiva** - Gradio para facilitar uso
- ✅ **Processamento em Tempo Real** - Resultado rápido e responsivo
- ✅ **Preservação de Contexto** - Tradução mantém tom e estilo original
- ✅ **Tratamento de Erros Robusto** - Logging detalhado
- ✅ **Sem Dependências Pesadas Adicionais** - Stack minimalista

---

## 🛠️ Arquitetura e Tecnologias

| Componente | Tecnologia | Versão | Descrição |
|---|---|---|---|
| **Linguagem** | Python | 3.8+ | Core da aplicação |
| **OCR** | EasyOCR | 1.7+ | Reconhecimento de texto multilíngue |
| **IA/Tradução** | Google Gemini | 1.5 Flash | Modelo generativo para tradução |
| **Visão** | OpenCV | 4.8+ | Processamento de imagem |
| **Imagem** | Pillow | 10.0+ | Manipulação e edição de imagens |
| **Web** | Gradio | 4.0+ | Interface web no navegador |
| **Config** | python-dotenv | 1.0+ | Gerenciamento de variáveis |

---

## 📦 Instalação

### Pré-requisitos

```bash
# Python 3.8+
python3 --version

# pip
pip3 --version

# (Opcional) CUDA para GPU acelerada
nvidia-smi  # Se tiver GPU NVIDIA
```

### Setup Rápido

```bash
# Clone o repositório
git clone https://github.com/PSilvestree/manga-translator.git
cd manga-translator

# Crie ambiente virtual
python3 -m venv venv

# Ative (Linux/macOS)
source venv/bin/activate

# Ative (Windows)
venv\Scripts\activate

# Instale dependências
pip install -r requirements.txt
```

### Arquivo requirements.txt

```
easyocr==1.7.1
google-generativeai==0.3.1
opencv-python==4.8.1.78
Pillow==10.0.1
gradio==4.13.0
python-dotenv==1.0.0
requests==2.31.0
```

---

## ⚙️ Configuração Inicial

### 1. **Obter Chave da API Google Gemini (Essencial)**

#### Passo 1: Criar conta e obter chave

1. Acesse [https://aistudio.google.com](https://aistudio.google.com)
2. Clique em **"Get API Key"** (canto superior esquerdo)
3. Clique em **"Create API key"**
4. Copie a chave gerada (será uma string longa)

#### Passo 2: Salvar configuração

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite .env e adicione sua chave
# Abra em seu editor favorito
nano .env  # ou code .env, vim .env, etc
```

**Arquivo `.env`:**
```
GEMINI_API_KEY=sua-chave-super-secreta-aqui
GRADIO_SHARE=False
DEBUG=False
```

⚠️ **NUNCA** versione `.env` no GitHub! Está no `.gitignore`.

### 2. **Testar Instalação**

```bash
python3 translator.py
```

**Saída esperada:**
```
Running on local URL:  http://127.0.0.1:7860

To create a public link, set `share=True` in `launch()`.
```

Acesse: **http://localhost:7860** no navegador

---

## 🚀 Como Usar

### Interface Web (Recomendado)

```bash
python3 translator.py
```

#### Passos:

1. **Escolha o método de entrada:**
   - 📤 **Upload:** Selecione arquivo `.jpg`, `.png`, `.gif`, `.webp`
   - 🔗 **URL:** Cole link direto de imagem

2. **Configurar OCR (opcional):**
   - Selecione idiomas: Japonês, Coreano, Chinês, Inglês
   - Padrão: Detecta automaticamente

3. **Clicar "Traduzir"**
   - Aguarde processamento (30-60 segundos)
   - Veja resultado em 3 abas:
     - 📄 **Texto Extraído** - OCR result
     - 🤖 **Tradução** - Tradução Gemini
     - 🖼️ **Imagem Editada** - Resultado final com texto PT-BR

### Uso Programático

```python
from manga_translator import MangaTranslator

# Inicializar
translator = MangaTranslator(api_key="sua-chave-aqui")

# Processar imagem local
resultado = translator.processar_imagem(
    caminho="pagina_manga.jpg",
    idiomas_ocr=["ja", "en"]  # Japonês + Inglês
)

# Acessar resultados
print("Texto extraído:", resultado["ocr_text"])
print("Tradução:", resultado["traducao"])
print("Imagem editada:", resultado["imagem_editada"])

# Ou processar por URL
resultado = translator.processar_url(
    url="https://example.com/manga_page.jpg"
)
```

---

## 📂 Estrutura do Projeto

```
manga-translator/
├── translator.py              # Arquivo principal
├── manga_translator/
│   ├── __init__.py
│   ├── ocr_engine.py          # Engine de OCR
│   ├── gemini_translator.py   # Integração Gemini
│   ├── image_editor.py        # Edição de imagens
│   └── utils.py               # Funções auxiliares
├── .env.example               # Template de configuração
├── .gitignore                 # Ignora .env e arquivos temporários
├── requirements.txt           # Dependências
├── README.md                  # Esta documentação
└── examples/
    ├── exemplo_input.jpg      # Imagem de exemplo
    └── exemplo_output.jpg     # Resultado esperado
```

---

## 🔍 Análise Técnica

### Pipeline de Processamento

```
┌──────────────────────────────────────────────────┐
│         ENTRADA: Imagem (URL ou Upload)          │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│  1. PRÉ-PROCESSAMENTO (OpenCV)                   │
│  ├─ Redimensionamento inteligente                │
│  ├─ Normalização de contraste (CLAHE)            │
│  ├─ Binarização (Otsu threshold)                 │
│  └─ Denoising (morphological operations)         │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│  2. OCR MULTILÍNGUE (EasyOCR)                    │
│  ├─ Detecção de texto                           │
│  ├─ Reconhecimento de caracteres                │
│  └─ Extração de bounding boxes                   │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│  3. PROCESSAMENTO DE TEXTO                       │
│  ├─ Limpeza de espaços vazios                    │
│  ├─ Detecção de idioma original                 │
│  └─ Segmentação por balões (opcional)           │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│  4. TRADUÇÃO COM IA (Google Gemini)              │
│  ├─ Context-aware prompt engineering            │
│  ├─ Preservação de tom e estilo                 │
│  └─ Validação de qualidade                      │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│  5. EDIÇÃO DE IMAGEM (Pillow + OpenCV)           │
│  ├─ Máscara de regiões de texto                 │
│  ├─ Inpainting/remoção de texto                 │
│  ├─ Renderização de novo texto                  │
│  └─ Ajuste de posicionamento                    │
└───────────────────┬──────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────┐
│         SAÍDA: Imagem traduzida + Texto          │
└──────────────────────────────────────────────────┘
```

### Componente: OCR Engine

```python
class OCREngine:
    """Processa imagens com EasyOCR multilíngue."""
    
    def __init__(self, idiomas=["ja", "en"]):
        self.reader = easyocr.Reader(idiomas)
    
    def extrair_texto(self, imagem_path):
        """Extrai texto com bounding boxes."""
        resultados = self.reader.readtext(imagem_path)
        # resultados = [(bbox, texto, confiança), ...]
        return resultados
```

### Componente: Tradução Gemini

```python
class GeminiTranslator:
    """Traduz texto usando Google Gemini 1.5."""
    
    def traduzir(self, texto, contexto="manga"):
        """Traduz mantendo tom e contexto."""
        prompt = f"""
        Você é um especialista em tradução de mangás para português brasileiro.
        Contexto: {contexto}
        Texto original: {texto}
        
        Traduza mantendo:
        - Expressões e onomatopeias típicas
        - Tom emocional
        - Formatação (pontuação especial)
        
        Responda APENAS com a tradução, sem explicações.
        """
        # ... chamada à API Gemini
```

---

## 📋 Exemplos de Uso

### Exemplo 1: Traduzir Uma Página Simples

```bash
python3 translator.py
# 1. Clique em "Browse files"
# 2. Selecione uma página de manga (JPG/PNG)
# 3. Clique em "Traduzir"
# Aguarde ~45 segundos
# Veja resultado nas 3 abas
```

### Exemplo 2: Processar via Script

```python
from manga_translator import MangaTranslator

translator = MangaTranslator(api_key="xyz...")

# Traduzir imagem local
resultado = translator.processar_imagem("manga_page.jpg")

# Salvar resultado
resultado["imagem_editada"].save("traducao_pt_br.jpg")
print(f"Tradução:\n{resultado['traducao']}")
```

### Exemplo 3: Batch Processing (Múltiplas Páginas)

```python
import os
from manga_translator import MangaTranslator

translator = MangaTranslator(api_key="xyz...")

pasta_entrada = "manga_capitulo_1/"
pasta_saida = "manga_capitulo_1_traduzido/"

os.makedirs(pasta_saida, exist_ok=True)

for arquivo in sorted(os.listdir(pasta_entrada)):
    if arquivo.endswith(('.jpg', '.png')):
        print(f"Processando {arquivo}...")
        resultado = translator.processar_imagem(
            f"{pasta_entrada}{arquivo}"
        )
        resultado["imagem_editada"].save(f"{pasta_saida}{arquivo}")
```

---

## 🔒 Segurança

⚠️ **CRÍTICO:**

- ❌ **NUNCA** versione `.env` com sua chave API
- ❌ **NUNCA** compartilhe sua chave Gemini
- ✅ Use `.gitignore` para proteger credenciais
- ✅ Regenere chave se ela vazar
- ✅ Monitore uso de API no Google Cloud Console

### .gitignore

```
.env
.env.local
__pycache__/
*.pyc
*.log
venv/
.vscode/
.idea/
temp/
output/
```

### Monitorar Uso de API

1. Acesse [Google Cloud Console](https://console.cloud.google.com)
2. Vá em **APIs & Services** → **Quotas**
3. Monitore chamadas do Gemini

---

## ⚙️ Personalização

### Mudar Fonte de Texto

```python
# Em image_editor.py
FONTE_PADRAO = "fonts/NotoSansJP-Bold.ttf"  # Fonte estilo manga
TAMANHO_FONTE = 20
CORLETRA = (0, 0, 0)  # Preto
```

### Ajustar Modelo OCR

```python
# Para velocidade (CPU rápido)
reader = easyocr.Reader(["ja", "en"], gpu=False)

# Para qualidade (GPU acelerado)
reader = easyocr.Reader(["ja", "en"], gpu=True)
```

### Alterar Prompt de Tradução

```python
# Em gemini_translator.py
SYSTEM_PROMPT = """
Você é um especialista em localização de mangás...
[Customize conforme necessário]
"""
```

---

## 🐛 Troubleshooting

### Problema: "ModuleNotFoundError: No module named 'easyocr'"

```bash
pip install -r requirements.txt
# ou
pip install easyocr google-generativeai gradio pillow opencv-python
```

### Problema: "API key not found"

- ✅ Verifique `.env` existe
- ✅ Verifique `GEMINI_API_KEY=xyz...` está correto
- ✅ Não há espaços extras

### Problema: "CUDA out of memory"

```python
# Desative GPU ou reduza batch size
reader = easyocr.Reader(["ja"], gpu=False)
```

### Problema: Texto traduzido sobreposto

Ajuste em `image_editor.py`:

```python
ESPACO_MINIMO = 10  # Pixels entre texto e borda
TAMANHO_FONTE = 18  # Reduza se necessário
```

### Problema: Resultado muito lento

- CPU: Use GPU acelerada (`gpu=True`)
- Reduza tamanho da imagem antes de processar
- Use modelo menor (Gemini 1.5 já é otimizado)

---

## 📈 Roadmap (Futuras Melhorias)

- [ ] **Download em lote** - URLs de capítulos (MangaDex, Naver)
- [ ] **Processamento de múltiplas páginas** - Parallelização
- [ ] **Fonte customizável** - Estilos variados
- [ ] **Detecção de balões** - Segmentação inteligente
- [ ] **Editor visual interativo** - Ajustar resultado manualmente
- [ ] **Histórico de traduções** - Banco de dados local
- [ ] **Suporte a mais idiomas** - Além de PT-BR
- [ ] **Otimização de velocidade** - Caching de modelos
- [ ] **API REST** - Para integração em outras aplicações
- [ ] **Dashboard** - Estatísticas e histórico

---

## 🧪 Testes

### Teste Manual

```bash
python3 translator.py
# Use imagem de exemplo em examples/
```

### Teste Unitário (Opcional)

```python
# test_translator.py
import pytest
from manga_translator import MangaTranslator

def test_ocr():
    translator = MangaTranslator()
    resultado = translator.processar_imagem("examples/manga_input.jpg")
    assert resultado["ocr_text"] != ""

def test_traducao():
    translator = MangaTranslator()
    resultado = translator.processar_imagem("examples/manga_input.jpg")
    assert resultado["traducao"] != ""
    assert "português" in resultado["traducao"] or len(resultado["traducao"]) > 0
```

---

## 🤝 Contribuições

Ideias para melhorar? Fique à vontade!

1. **Fork** o repositório
2. **Crie uma branch:** `git checkout -b feature/sua-feature`
3. **Implemente** com testes
4. **Commit:** `git commit -m 'Adiciona feature X'`
5. **Push:** `git push origin feature/sua-feature`
6. **Pull Request:** Descreva sua mudança

---

## 📄 Licença

MIT - Livre para uso pessoal e educacional.

**Aviso Legal:**
- ✅ Use para tradução pessoal de mangas
- ✅ Respeite direitos autorais dos mangakás
- ❌ NÃO distribua mangás traduzidos sem permissão
- ❌ NÃO use para fins comerciais sem autorização

---

## 👨‍💻 Autor

**Paulo Silvestre**  
*Mestrando em História • Universidade Estadual de Maringá (UEM)*  
Combinando IA e paixão por mangás! 🤖📚

- 📧 **Email:** seu-email@example.com
- 🔗 **LinkedIn:** [paulosilvestree](https://www.linkedin.com/in/paulosilvestree)
- 🐙 **GitHub:** [@PSilvestree](https://github.com/PSilvestree)

---

## 📚 Referências

- [EasyOCR Documentation](https://github.com/JaidedAI/EasyOCR)
- [Google Gemini API](https://aistudio.google.com/app/apikey)
- [Gradio Documentation](https://www.gradio.app/)
- [OpenCV Python](https://docs.opencv.org/master/)
- [Pillow Image Library](https://pillow.readthedocs.io/)

---

## 💡 Dicas de Uso

1. **Qualidade OCR:** Imagens nítidas resultam em melhor tradução
2. **Contexto:** Mencione tipo de manga (shonen, romance, etc) para melhor resultado
3. **Edição:** Você pode editar tradução manualmente se necessário
4. **Múltiplas páginas:** Use batch processing para capítulos inteiros

---

**Versão:** 1.0.0  
**Última atualização:** 2026-04-25  
**Status:** Beta (melhorias contínuas) 🚀
