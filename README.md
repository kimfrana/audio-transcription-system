# 🎙️ Sistema Inteligente de Transcrição de Áudio - Dual Engine

<div align="center">

![Node.js](https://img.shields.io/badge/Node.js-18+-339933?style=flat&logo=node.js&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Express](https://img.shields.io/badge/Express-5.x-000000?style=flat&logo=express&logoColor=white)
![Whisper](https://img.shields.io/badge/Whisper-OpenAI-412991?style=flat)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

**Sistema profissional de transcrição de áudio com arquitetura dual-engine, suportando processamento local via GPU e processamento cloud via Groq API**

[Sobre](#-sobre-o-projeto) • [Características](#-características) • [Tecnologias](#-stack-tecnológico) • [Instalação](#-instalação) • [Uso](#-como-usar) • [Arquitetura](#-arquitetura)

</div>

---

## 📋 Sobre o Projeto

Sistema desenvolvido para **transcrição automática de reuniões de condomínio** em português brasileiro, com foco em:
- ✅ **Alta precisão** na transcrição
- ✅ **Flexibilidade** de processamento (local ou cloud)
- ✅ **Privacidade** de dados sensíveis (LGPD compliant)
- ✅ **Escalabilidade** para arquivos grandes
- ✅ **Otimização** de custos e velocidade

### 🎯 Caso de Uso

Automação de geração de atas de condomínio, eliminando transcrição manual e reduzindo o tempo de produção de **horas para minutos**. O sistema processa cerca de **3 horas de áudio/mês** com qualidade profissional.

### 🏆 Diferenciais Técnicos

- **Dual Engine Architecture**: Primeiro sistema híbrido local/cloud para transcrição
- **Smart Routing**: Seleção automática de engine baseada em tamanho de arquivo e configuração
- **Automatic Chunking**: Divisão inteligente de arquivos grandes para processamento distribuído
- **Fallback Mechanism**: Alta disponibilidade com fallback automático para GPU local

---

## ✨ Características

### 🔄 **Dual Engine Architecture**

Sistema inovador com **dois engines independentes**:

| Feature | Local Engine (GPU) | Groq Engine (Cloud) |
|---------|-------------------|---------------------|
| **Tecnologia** | faster-whisper + CUDA | Groq LPU API |
| **Hardware** | NVIDIA GTX 1650 4GB | Cloud (Groq Infrastructure) |
| **Modelo** | Whisper Small | Whisper Large v3 Turbo |
| **Velocidade** | ~10-12 min (40 min áudio) | ~1-2 min (40 min áudio) |
| **Privacidade** | ✅ Total (offline) | ⚠️ Requer upload (API) |
| **Limite Arquivo** | ❌ Sem limite | 25MB (com chunking automático) |
| **Custo** | 🆓 Gratuito | 🆓 Gratuito (14.400 req/dia) |
| **Internet** | ❌ Não requer | ✅ Obrigatório |
| **Uso Ideal** | Dados sensíveis/grandes | Velocidade crítica |

### 🧩 **Features Avançados**

#### 🔀 **Smart Router**
- Seleção automática de engine baseada em tamanho de arquivo
- Fallback inteligente em caso de falha
- Configuração via variável de ambiente

#### ✂️ **Automatic Chunking** (Groq Engine)
- Divisão automática de arquivos >25MB
- Chunks de ~20MB para otimização
- Processamento sequencial com concatenação
- Limpeza automática de arquivos temporários

#### 📊 **Real-time Progress**
- Progress tracking via JSON streaming
- Informações de tempo decorrido e restante
- Status de chunks (chunking engine)

#### 🛡️ **Error Handling**
- Retry automático em falhas de rede
- Validação de API key
- Mensagens de erro descritivas

#### 🎵 **Audio Preprocessing**
- Conversão automática para 16kHz mono
- Otimização para Whisper
- Suporte a múltiplos formatos (MP3, WAV, M4A, etc.)

---

## 🛠️ Stack Tecnológico

### **Backend & API**
```
Node.js 18+         → Runtime JavaScript
Express 5.1.0       → Framework HTTP
Multer 2.0.2        → Upload de arquivos
dotenv 17.2.3       → Gerenciamento de variáveis de ambiente
```

### **Machine Learning & Audio Processing**
```
Python 3.13         → Runtime ML
OpenAI Whisper      → Modelo de transcrição
faster-whisper 1.2  → Engine GPU-optimized (CTranslate2)
Groq API 0.34       → LPU cloud processing
FFmpeg              → Audio preprocessing e chunking
```

### **CUDA Stack** (Local Engine)
```
CUDA 12.0           → GPU acceleration
PyTorch 2.7.1       → ML framework
nvidia-cublas-cu12  → Linear algebra GPU
nvidia-cudnn-cu12   → Deep learning primitives
```

### **Competências Demonstradas**

- ✅ **Backend Development**: REST API, file upload, streaming responses
- ✅ **Python Integration**: subprocess communication, JSON parsing, error handling
- ✅ **Machine Learning**: Model deployment, GPU optimization, inference
- ✅ **Cloud Integration**: External API usage, rate limiting, chunking strategies
- ✅ **Audio Processing**: FFmpeg automation, format conversion, chunking
- ✅ **DevOps**: Environment configuration, 12-factor app, deployment-ready
- ✅ **System Design**: Dual-engine architecture, smart routing, fallback mechanisms

---

## 📥 Instalação

### **Pré-requisitos**

| Requisito | Versão | Obrigatório | Link |
|-----------|--------|-------------|------|
| Node.js | 18+ | ✅ Sim | [Download](https://nodejs.org/) |
| Python | 3.11+ | ✅ Sim | [Download](https://www.python.org/) |
| FFmpeg | Latest | ✅ Sim | [Download](https://ffmpeg.org/) |
| NVIDIA GPU | CUDA 11+ | ⚠️ Opcional* | - |
| Groq API Key | - | ⚠️ Opcional** | [Get Key](https://console.groq.com/) |

*Necessário apenas para Local Engine  
**Necessário apenas para Groq Engine

---

### **Instalação Rápida**

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/POC-ATA.git
cd POC-ATA

# 2. Instale dependências Node.js
npm install

# 3. Instale dependências Python
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edite .env com suas configurações

# 5. Inicie o servidor
npm start
```

Servidor rodando em: `http://localhost:3000` ✅

---

### **Configuração Detalhada**

#### 1️⃣ **Configurar Engine**

Edite o arquivo `.env`:

```env
# Opção 1: Local Engine (GPU)
TRANSCRIPTION_ENGINE=local
# Privacidade total, sem limites de tamanho

# Opção 2: Groq Engine (Cloud)
TRANSCRIPTION_ENGINE=groq
GROQ_API_KEY=gsk_xxxxxxxxxxxxx
# Ultra-rápido, requer API key gratuita
```

#### 2️⃣ **Obter Groq API Key** (se usar Groq)

1. Acesse: https://console.groq.com/keys
2. Crie uma conta (gratuito)
3. Clique em "Create API Key"
4. Copie a chave e cole no `.env`

---

## 🎯 Como Usar

### **API REST**

#### **Endpoint Principal**
```
POST /transcribe
Content-Type: multipart/form-data
```

#### **Exemplo cURL**
```bash
curl -X POST http://localhost:3000/transcribe \
  -F "audio=@reuniao.mp3"
```

#### **Exemplo JavaScript (Fetch)**
```javascript
const formData = new FormData();
formData.append('audio', audioFile);

const response = await fetch('http://localhost:3000/transcribe', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result.transcript);
```

#### **Exemplo Python (requests)**
```python
import requests

files = {'audio': open('reuniao.mp3', 'rb')}
response = requests.post('http://localhost:3000/transcribe', files=files)
result = response.json()
print(result['transcript'])
```

---

### **Resposta da API**

```json
{
  "transcript": "Texto completo da transcrição da reunião...",
  "engine": "groq",
  "processingTime": "1m 23s",
  "fileSize": "18.5 MB",
  "chunks": 1
}
```

---

### **Trocar Entre Engines**

Simplesmente edite `.env` e reinicie o servidor:

```env
# GPU Local (privacidade)
TRANSCRIPTION_ENGINE=local

# Groq API (velocidade)
TRANSCRIPTION_ENGINE=groq
GROQ_API_KEY=gsk_xxxxx
```

**Fallback Automático**: Sistema usa GPU local automaticamente quando:
- ✅ Arquivo > 25MB (Groq não suporta)
- ✅ API key inválida ou expirada
- ✅ Groq API indisponível

---

## 🏗️ Arquitetura

### **Diagrama de Sistema**

```
┌─────────────────────────────────────────────────────┐
│                   Cliente (HTTP)                     │
│            POST /transcribe (multipart)              │
└─────────────────────┬───────────────────────────────┘
                      │
                      ▼
         ┌────────────────────────┐
         │   server.js (Express)  │
         │   - Multer upload      │
         │   - Validação          │
         │   - Progress parsing   │
         └────────┬───────────────┘
                  │
       ┌──────────┴──────────┐
       │    config.js        │
       │   🧠 Smart Router   │
       │   - getFileSizeMB() │
       │   - selectEngine()  │
       └──────────┬──────────┘
                  │
         ┌────────┴────────┐
         │                 │
    ┌────▼─────────┐  ┌────▼────────────────────┐
    │ LOCAL ENGINE │  │ GROQ ENGINE             │
    │ (GPU CUDA)   │  │ ┌─────────────────────┐ │
    │              │  │ │ <25MB: single file  │ │
    │ transcriber  │  │ │ transcriber-groq.py │ │
    │   .py        │  │ └─────────────────────┘ │
    │              │  │ ┌─────────────────────┐ │
    │ - Whisper    │  │ │ >25MB: chunking     │ │
    │   Small      │  │ │ transcriber-groq-   │ │
    │ - beam_size=5│  │ │   chunked.py        │ │
    │ - VAD filter │  │ └─────────────────────┘ │
    └──────────────┘  └─────────────────────────┘
         │                      │
         └──────────┬───────────┘
                    │
                    ▼
           ┌────────────────┐
           │  Transcription │
           │     Result     │
           │   (JSON)       │
           └────────────────┘
```

### **Fluxo de Processamento**

#### **Groq Engine (>25MB) - Chunking**
```
1. split_audio_by_size() 
   └─> Calcula duração total (ffprobe)
   └─> Divide em chunks de ~20MB
   
2. Para cada chunk:
   └─> ffmpeg -ss start -t duration -b:a 128k chunk.mp3
   └─> transcribe_with_groq(chunk)
   └─> Progress: {"type":"chunk_progress", "current":n, "total":N}
   
3. Concatenar resultados
   └─> " ".join(all_transcriptions)
   
4. Cleanup
   └─> os.remove(chunk_files)
```

#### **Local Engine - GPU**
```
1. preprocess_audio()
   └─> ffmpeg -ar 16000 -ac 1 (mono)
   
2. WhisperModel.transcribe()
   └─> device="cuda", compute_type="float16"
   └─> beam_size=5, vad_filter=True
   └─> Progress: {"type":"progress", "progress":%, "elapsed":s}
   
3. Retorna texto completo
```

---

## 📊 Benchmarks e Performance

### **Teste Comparativo**

**Áudio**: 40 minutos de reunião de condomínio  
**Hardware**: NVIDIA GTX 1650 4GB, Intel Core i5, 16GB RAM

| Métrica | Local (GPU) | Groq (API) | Melhoria |
|---------|-------------|------------|----------|
| **Tempo de Processamento** | ~10-12 min | ~1-2 min | **6-10x mais rápido** |
| **Qualidade (WER)** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Equivalente |
| **Custo por hora** | R$ 0,00 | R$ 0,00* | Ambos gratuitos |
| **Privacidade** | ✅ Total | ⚠️ Upload | - |
| **Limite de tamanho** | ∞ | 25MB** | - |

*Dentro do free tier (14.400 req/dia)  
**Com chunking automático, sem limite prático

### **Casos de Uso Recomendados**

| Cenário | Engine Recomendado | Motivo |
|---------|-------------------|--------|
| **Dados sensíveis (LGPD)** | Local | Privacidade total, dados não saem |
| **Prototipação rápida** | Groq | Velocidade 10x, feedback rápido |
| **Produção (baixo volume)** | Groq | Gratuito até 14.400 req/dia |
| **Produção (alto volume)** | Local | Sem limites de API |
| **Arquivos >100MB** | Local | Groq requer chunking |

---

## 📁 Estrutura do Projeto

```
POC-ATA/
├── 📄 server.js                     # API REST Express
│   ├── Multer upload handler
│   ├── Smart router (config.js)
│   ├── Progress streaming parser
│   └── Error handling & logging
│
├── ⚙️ config.js                     # Configuração centralizada
│   ├── dotenv loading
│   ├── getTranscriberConfig()
│   └── Engine selection logic
│
├── 🐍 transcriber.py                # Local GPU Engine
│   ├── CUDA DLL loading
│   ├── WhisperModel (small, float16)
│   ├── Audio preprocessing (ffmpeg)
│   └── Progress tracking (JSON stderr)
│
├── ☁️ transcriber-groq.py           # Groq Single File Engine
│   ├── Groq client initialization
│   ├── File size validation (<25MB)
│   └── API transcription call
│
├── ✂️ transcriber-groq-chunked.py   # Groq Chunking Engine
│   ├── split_audio_by_size()
│   ├── ffmpeg chunking logic
│   ├── Sequential processing
│   └── Concatenation & cleanup
│
├── 📦 package.json                  # Node.js dependencies
├── 📦 requirements.txt              # Python dependencies
├── 🔐 .env                          # Environment config (gitignored)
├── 📝 .env.example                  # Environment template
├── 🚫 .gitignore                    # Git exclusions
├── 📖 README.md                     # Este arquivo
└── 📘 GUIA-RAPIDO.md                # Guia rápido PT-BR
```

---

## 🔧 Troubleshooting

### **Problemas Comuns**

#### ❌ "GROQ_API_KEY não configurada"
```bash
# Solução: Adicione sua chave no .env
echo 'GROQ_API_KEY=gsk_xxxxx' >> .env
```

#### ❌ "GPU não detectada"
```bash
# Verificar instalação CUDA
nvidia-smi

# Se não funcionar, use Groq como alternativa
echo 'TRANSCRIPTION_ENGINE=groq' >> .env
```

#### ❌ "FFmpeg not found"
```bash
# Windows (scoop)
scoop install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

#### ❌ "Arquivo muito grande" (Groq)
**Solução automática**: Sistema detecta arquivos >25MB e usa:
1. `transcriber-groq-chunked.py` (chunking automático)
2. Fallback para Local Engine se chunking falhar

#### ❌ "Connection error" (Groq)
**Solução automática**: Fallback para Local Engine

---

## 🚀 Deploy

### **Variáveis de Ambiente**

```env
# Engine selection
TRANSCRIPTION_ENGINE=local|groq

# Groq API (se usar cloud)
GROQ_API_KEY=gsk_xxxxx

# Server config (opcional)
PORT=3000
NODE_ENV=production
```

### **Docker** (futuro)
```dockerfile
# Exemplo de Dockerfile (a implementar)
FROM node:18-slim
# ... configuração
```

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. **Fork** o projeto
2. Crie uma **branch** para sua feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. **Push** para a branch (`git push origin feature/AmazingFeature`)
5. Abra um **Pull Request**

### **Diretrizes**
- Mantenha o código limpo e documentado
- Adicione testes para novas features
- Atualize a documentação

---

## 📄 Licença

Este projeto está sob a licença **MIT**. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 👨‍💻 Autor

**Kim Fernandes**  
Desenvolvedor Full-Stack | Machine Learning Engineer

- 🌐 GitHub: [@seu-usuario](https://github.com/seu-usuario)
- 💼 LinkedIn: [seu-perfil](https://linkedin.com/in/seu-perfil)
- 📧 Email: seu-email@exemplo.com

---

## 🙏 Agradecimentos

- [OpenAI Whisper](https://github.com/openai/whisper) - Modelo de transcrição revolucionário
- [Groq](https://groq.com) - LPU cloud processing infrastructure
- [faster-whisper](https://github.com/guillaumekln/faster-whisper) - Engine GPU-optimized
- [FFmpeg](https://ffmpeg.org) - Swiss army knife do processamento de áudio
- Comunidade open-source de IA e ML

---

<div align="center">

**⭐ Se este projeto foi útil, considere dar uma estrela! ⭐**

Desenvolvido com ❤️ para automação de atas de condomínio

[⬆ Voltar ao topo](#-sistema-inteligente-de-transcrição-de-áudio---dual-engine)

</div>

### **1. Configuração inicial**

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite .env e escolha o engine
nano .env
```

**Opções no `.env`:**

```env
# Para usar GPU local (padrão)
TRANSCRIPTION_ENGINE=local

# Para usar Groq API (rápido)
TRANSCRIPTION_ENGINE=groq
GROQ_API_KEY=sua_chave_aqui
```

### **2. Obter Groq API Key** (se usar Groq)

1. Acesse: https://console.groq.com/keys
2. Crie conta (grátis)
3. Clique em "Create API Key"
4. Copie a chave
5. Cole no `.env`

### **3. Instalar dependências**

```bash
# Python
pip install -r requirements.txt

# Node.js
npm install
```

### **4. Iniciar servidor**

```bash
npm start
```

### **5. Transcrever áudio**

```bash
curl -X POST http://localhost:3000/transcribe -F "audio=@reuniao.mp3"
```

---

## 🎛️ Switching entre Engines

### **Usar GPU Local:**
```env
TRANSCRIPTION_ENGINE=local
```
✅ Privado  
✅ Sem limite de tamanho  
⏱️ ~10-12 min (40 min de áudio)

### **Usar Groq API:**
```env
TRANSCRIPTION_ENGINE=groq
GROQ_API_KEY=gsk_xxxxx
```
⚡ Ultra rápido  
✅ ~1 min (40 min de áudio)  
⚠️ Max 25MB por arquivo

---

## 🔄 Fallback Automático

O sistema **automaticamente** usa GPU local se:
- Groq configurado mas arquivo > 25MB
- Groq configurado mas API key inválida
- Groq indisponível

Você não precisa fazer nada! 😊

---

## 📁 Estrutura de Arquivos

```
POC-ATA/
├── server.js              # Servidor Node.js com router
├── config.js              # Configuração de engines
├── transcriber.py         # Engine LOCAL (GPU)
├── transcriber-groq.py    # Engine GROQ (API)
├── .env                   # Configuração (não commitar!)
├── .env.example           # Template de configuração
├── requirements.txt       # Dependências Python
└── package.json           # Dependências Node.js
```

---

## 💡 Dicas

### **Para desenvolvimento/testes:**
Use **Groq** (ultra rápido)

### **Para produção (atas confidenciais):**
Use **Local** (privacidade total)

### **Para arquivos grandes (>25MB):**
Sistema usa **Local** automaticamente

---

## 🐛 Troubleshooting

**Erro "GROQ_API_KEY não configurada":**
- Edite `.env` e adicione sua chave

**Erro "Arquivo muito grande":**
- Arquivo > 25MB não funciona no Groq
- Sistema usa GPU local automaticamente

**GPU não detectada:**
- Verifique se CUDA está instalado
- Verifique drivers NVIDIA

---

## 📊 Comparação de Performance

| Métrica | Local (GPU) | Groq (API) |
|---------|-------------|------------|
| **Velocidade** | ~10 min | ~1 min |
| **Privacidade** | ✅ Total | ⚠️ Cloud |
| **Custo** | R$ 0 | R$ 0* |
| **Limite tamanho** | ∞ | 25MB |
| **Qualidade** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

*Grátis até 14.400 req/dia

---

Feito com ❤️ para atas de condomínio
