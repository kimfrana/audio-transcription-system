# 🏗️ Arquitetura do Sistema

## Índice
- [Visão Geral](#visão-geral)
- [Componentes](#componentes)
- [Fluxo de Dados](#fluxo-de-dados)
- [Decisões de Design](#decisões-de-design)
- [Escalabilidade](#escalabilidade)

---

## Visão Geral

O sistema implementa uma **arquitetura dual-engine** para transcrição de áudio, oferecendo flexibilidade entre processamento local (GPU) e cloud (Groq API).

### Princípios Arquiteturais

1. **Separation of Concerns**: Cada engine é independente e intercambiável
2. **Smart Routing**: Seleção automática baseada em contexto
3. **Graceful Degradation**: Fallback automático em caso de falha
4. **12-Factor App**: Configuração via environment variables
5. **Real-time Feedback**: Progress streaming para melhor UX

---

## Componentes

### 1. **API Layer** (`server.js`)

**Responsabilidades:**
- Receber uploads de arquivo via HTTP multipart
- Validar arquivos (tipo, tamanho)
- Rotear para engine apropriado
- Parse de progress JSON do stderr
- Streaming de progresso para cliente

**Tecnologias:**
- Express.js 5.1.0
- Multer 2.0.2 (upload handler)
- Node.js child_process (spawn Python)

**Endpoints:**
```
POST /transcribe
  - Content-Type: multipart/form-data
  - Field: audio (arquivo)
  - Response: JSON com transcription
```

**Fluxo interno:**
```javascript
1. Multer salva arquivo em uploads/
2. getTranscriberConfig(filePath) determina engine
3. spawn("python", [script, args])
4. Parse stderr JSON (progress, info, error)
5. Retorna transcription + metadata
```

---

### 2. **Configuration Layer** (`config.js`)

**Responsabilidades:**
- Carregar variáveis de ambiente (.env)
- Implementar lógica de seleção de engine
- Validar configuração (API keys, etc.)
- Retornar configuração para cada transcription request

**Smart Router Logic:**
```javascript
function getTranscriberConfig(filePath) {
  const engine = process.env.TRANSCRIPTION_ENGINE || 'local';
  
  if (engine === 'groq') {
    const fileSizeMB = getFileSizeMB(filePath);
    
    if (fileSizeMB > GROQ_MAX_FILE_SIZE_MB) {
      return {
        script: 'transcriber-groq-chunked.py',
        args: [filePath, GROQ_API_KEY]
      };
    }
    
    return {
      script: 'transcriber-groq.py',
      args: [filePath, GROQ_API_KEY]
    };
  }
  
  return {
    script: 'transcriber.py',
    args: [filePath]
  };
}
```

**Decisões de Roteamento:**
- `TRANSCRIPTION_ENGINE=local` → Local GPU
- `TRANSCRIPTION_ENGINE=groq` + arquivo <25MB → Groq single file
- `TRANSCRIPTION_ENGINE=groq` + arquivo >25MB → Groq chunked
- Groq falha → Fallback para Local

---

### 3. **Local Engine** (`transcriber.py`)

**Responsabilidades:**
- Transcrição local usando GPU NVIDIA
- Preprocessamento de áudio (FFmpeg)
- Progress tracking em tempo real
- Otimização de qualidade (beam search, VAD)

**Pipeline:**
```python
1. CUDA DLL Loading
   └─> os.add_dll_directory() para nvidia packages
   
2. Audio Preprocessing
   └─> ffmpeg -i input.mp3 -ar 16000 -ac 1 output.wav
   
3. Model Loading
   └─> WhisperModel("small", device="cuda", compute_type="float16")
   
4. Transcription
   └─> transcribe(beam_size=5, language="pt", vad_filter=True)
   └─> Progress callback → JSON stderr
   
5. Result
   └─> JSON stdout: {"transcript": "..."}
```

**Otimizações:**
- `beam_size=5`: Balanço qualidade/velocidade
- `float16`: Reduz uso de VRAM (4GB GTX 1650)
- `vad_filter=True`: Remove silêncios
- `num_workers=2`: Paralelização de decode
- `initial_prompt`: Contexto de reunião

**Dependências:**
- faster-whisper 1.2.1
- PyTorch 2.7.1+cu118
- CUDA 12.0
- FFmpeg

---

### 4. **Groq Single File Engine** (`transcriber-groq.py`)

**Responsabilidades:**
- Transcrição via Groq API para arquivos <25MB
- Validação de tamanho de arquivo
- Error handling de API

**Pipeline:**
```python
1. Validation
   └─> Check file size < 25MB
   └─> Check API key válida
   
2. API Call
   └─> client.audio.transcriptions.create()
   └─> model: "whisper-large-v3-turbo"
   └─> language: "pt"
   
3. Result
   └─> JSON stdout: {"transcript": "..."}
```

**Características:**
- Velocidade: ~1-2 min para 40 min de áudio
- Modelo: Whisper Large v3 Turbo (mais preciso que Small)
- Rate limit: 14.400 requisições/dia (free tier)

---

### 5. **Groq Chunking Engine** (`transcriber-groq-chunked.py`)

**Responsabilidades:**
- Processar arquivos >25MB via chunking
- Divisão inteligente de áudio
- Concatenação de resultados
- Cleanup de arquivos temporários

**Pipeline:**
```python
1. Audio Analysis
   └─> ffprobe para obter duração total
   └─> Calcular número de chunks (~20MB cada)
   
2. Chunking
   └─> Para cada chunk:
       └─> ffmpeg -ss start -t duration -b:a 128k chunk.mp3
       └─> Salvar em temp/ com UUID
   
3. Sequential Processing
   └─> Para cada chunk file:
       └─> transcribe_with_groq(chunk)
       └─> Progress: {"type":"chunk_progress", "current":n, "total":N}
       └─> Append resultado
   
4. Concatenation
   └─> full_transcript = " ".join(all_transcriptions)
   
5. Cleanup
   └─> os.remove(chunk_file) for all chunks
```

**Otimizações:**
- Chunk size: 20MB (buffer de 5MB para segurança)
- Re-encoding: `-b:a 128k` garante chunks válidos
- Error handling: Retry em falhas de conexão
- Rate limiting: Delay entre chunks se necessário

---

## Fluxo de Dados

### **Cenário 1: Local Engine**

```
┌─────────┐
│ Cliente │
└────┬────┘
     │ POST /transcribe (reuniao.mp3, 45MB)
     ▼
┌────────────────┐
│   server.js    │
│   - Multer     │
└────┬───────────┘
     │ getTranscriberConfig()
     ▼
┌────────────────┐
│   config.js    │
│  TRANS=local   │
└────┬───────────┘
     │ spawn("python", ["transcriber.py", "uploads/file.mp3"])
     ▼
┌────────────────────────────┐
│      transcriber.py        │
│  1. preprocess_audio()     │
│     ffmpeg -ar 16000       │
│  2. WhisperModel.load()    │
│  3. transcribe()           │
│     └─> Progress stderr    │
│  4. Return transcript      │
└────┬───────────────────────┘
     │ stdout: {"transcript": "..."}
     ▼
┌────────────────┐
│   server.js    │
│  Parse result  │
└────┬───────────┘
     │ JSON response
     ▼
┌─────────┐
│ Cliente │
│ Result  │
└─────────┘

Tempo: ~10-12 min para 40 min de áudio
```

---

### **Cenário 2: Groq Single File (<25MB)**

```
┌─────────┐
│ Cliente │
└────┬────┘
     │ POST /transcribe (reuniao.mp3, 18MB)
     ▼
┌────────────────┐
│   server.js    │
└────┬───────────┘
     │
     ▼
┌────────────────┐
│   config.js    │
│  TRANS=groq    │
│  Size: 18MB    │
└────┬───────────┘
     │ spawn("python", ["transcriber-groq.py", "file.mp3", "API_KEY"])
     ▼
┌────────────────────────────┐
│   transcriber-groq.py      │
│  1. Validate size (<25MB)  │
│  2. Groq API call          │
│     client.audio.trans...  │
│  3. Return transcript      │
└────┬───────────────────────┘
     │ stdout: {"transcript": "..."}
     ▼
┌────────────────┐
│   server.js    │
└────┬───────────┘
     │
     ▼
┌─────────┐
│ Cliente │
└─────────┘

Tempo: ~1-2 min para 40 min de áudio
```

---

### **Cenário 3: Groq Chunked (>25MB)**

```
┌─────────┐
│ Cliente │
└────┬────┘
     │ POST /transcribe (reuniao.mp3, 38.7MB)
     ▼
┌────────────────┐
│   server.js    │
└────┬───────────┘
     │
     ▼
┌────────────────┐
│   config.js    │
│  TRANS=groq    │
│  Size: 38.7MB  │
└────┬───────────┘
     │ spawn("python", ["transcriber-groq-chunked.py", ...])
     ▼
┌────────────────────────────────────┐
│  transcriber-groq-chunked.py       │
│  1. ffprobe → duration: 2400s      │
│  2. Calculate chunks: 2 chunks     │
│     └─> Chunk 1: 0-1200s (20MB)   │
│     └─> Chunk 2: 1200-2400s (18MB)│
│  3. Process chunk 1                │
│     └─> ffmpeg split               │
│     └─> Groq API                   │
│     └─> Progress: 1/2              │
│  4. Process chunk 2                │
│     └─> ffmpeg split               │
│     └─> Groq API                   │
│     └─> Progress: 2/2              │
│  5. Concatenate results            │
│  6. Cleanup temp files             │
└────┬───────────────────────────────┘
     │ stdout: {"transcript": "...", "chunks": 2}
     ▼
┌────────────────┐
│   server.js    │
└────┬───────────┘
     │
     ▼
┌─────────┐
│ Cliente │
└─────────┘

Tempo: ~2-3 min para 40 min de áudio (2 chunks)
```

---

## Decisões de Design

### **1. Por que Dual Engine?**

**Problema:** Necessidade conflitante de velocidade vs. privacidade

**Solução:** Dois engines especializados:
- **Local**: Privacidade total (LGPD), sem limites
- **Groq**: Velocidade 10x, ideal para prototipação

**Trade-offs:**
- ✅ Flexibilidade máxima
- ✅ Fallback automático
- ⚠️ Complexidade aumentada
- ⚠️ Manutenção de dois codebases

---

### **2. Por que Chunking em vez de Streaming?**

**Problema:** Groq API limita arquivos a 25MB

**Alternativas consideradas:**
1. ❌ **Upload streaming**: API não suporta
2. ❌ **Compressão**: Perda de qualidade
3. ✅ **Chunking**: Divisão em partes menores

**Implementação escolhida:**
- Chunks de ~20MB (buffer de segurança)
- Re-encoding com FFmpeg (`-b:a 128k`)
- Processamento sequencial
- Concatenação de resultados

**Por que não paralelo?**
- Rate limiting da API
- Complexidade de sincronização
- Benefício marginal (chunks já processam rápido)

---

### **3. Por que JSON via stderr para Progress?**

**Problema:** Como comunicar progresso do Python para Node.js?

**Alternativas:**
1. ❌ **Polling arquivo**: Overhead de I/O
2. ❌ **Socket**: Complexidade desnecessária
3. ✅ **JSON via stderr**: Simples e eficiente

**Vantagens:**
- Parse fácil com `JSON.parse()`
- Não interfere com stdout (resultado final)
- Suportado nativamente por `spawn()`

**Formato:**
```json
{"type": "progress", "progress": 45, "elapsed": "2m 15s", "remaining": "2m 45s"}
{"type": "chunk_progress", "current": 1, "total": 3}
{"type": "info", "message": "Processing chunk 2/3"}
{"type": "error", "message": "API rate limit exceeded"}
```

---

### **4. Por que faster-whisper em vez de Whisper original?**

**Comparação:**

| Feature | openai-whisper | faster-whisper |
|---------|----------------|----------------|
| Velocidade | 1x | **4x** |
| VRAM | 6-8GB | **2-4GB** |
| Backend | PyTorch | **CTranslate2** (otimizado) |
| Qualidade | Baseline | **Equivalente** |

**Decisão:** faster-whisper permite rodar em GTX 1650 (4GB VRAM)

---

### **5. Por que Whisper Small em vez de Large?**

**Trade-offs:**

| Modelo | VRAM | Velocidade | Qualidade |
|--------|------|------------|-----------|
| Large | 10GB | ~40 min | 100% |
| Medium | 5GB | ~15 min | 98% |
| **Small** | **2GB** | **~10 min** | **95%** |
| Base | 1GB | ~5 min | 90% |

**Decisão:** Small oferece melhor balanço para GTX 1650

**Compensação:** Groq usa Large v3 Turbo quando velocidade é crítica

---

## Escalabilidade

### **Limitações Atuais**

1. **Processing sequencial**: Um arquivo por vez
2. **Sincronous API**: Bloqueia até finalizar
3. **Local storage**: uploads/ pode crescer

---

### **Melhorias Futuras**

#### **1. Job Queue (Bull/Redis)**
```
Cliente → API → Queue → Workers → Database
```

**Benefícios:**
- Múltiplos workers paralelos
- Retry automático
- Progress tracking persistente
- Priorização de jobs

---

#### **2. Async Processing + Webhooks**
```javascript
// Cliente envia arquivo
POST /transcribe
→ Response: { jobId: "abc123", status: "queued" }

// Polling ou webhook
GET /transcribe/abc123
→ Response: { status: "processing", progress: 45 }

// Finalizado
Webhook → callback_url
→ { jobId: "abc123", transcript: "..." }
```

---

#### **3. Horizontal Scaling**

**Load Balancer:**
```
             ┌─ API Instance 1 (Local GPU 1)
Client → LB ─┼─ API Instance 2 (Local GPU 2)
             └─ API Instance 3 (Groq only)
```

**Considerations:**
- Shared storage (S3/NFS) para uploads/
- Database para job status
- GPU instances mais caras

---

#### **4. Microservices Architecture**

```
┌──────────────┐
│  API Gateway │
└──────┬───────┘
       │
   ┌───┴───┐
   │       │
┌──▼──┐ ┌──▼──────┐
│ GPU │ │  Groq   │
│ Svc │ │  Svc    │
└─────┘ └─────────┘
```

**Benefícios:**
- Escalabilidade independente
- Deployments separados
- Fault isolation

---

## Performance Tuning

### **Local Engine Optimizations**

```python
# 1. Compute Type
compute_type="float16"  # 2x faster, metade VRAM
# vs "int8_float16" (mais rápido, menos qualidade)

# 2. Beam Size
beam_size=5  # Balanço qualidade/velocidade
# vs beam_size=1 (3x faster, qualidade -10%)

# 3. VAD Filter
vad_filter=True  # Remove silêncios, 20% faster

# 4. Num Workers
num_workers=2  # Paralelização de decode
# Limited by CPU cores
```

**Current Settings:**
- GTX 1650: `beam_size=5`, `float16`, `num_workers=2`
- RTX 3090: Poderia usar `beam_size=10`, `float32`, `num_workers=4`

---

### **Groq Chunking Optimizations**

```python
# 1. Chunk Size
MAX_CHUNK_SIZE_MB = 20  # Buffer de 5MB (Groq limit: 25MB)

# 2. Audio Bitrate
ffmpeg_args = ["-b:a", "128k"]  # Balanço tamanho/qualidade
# vs 192k (melhor qualidade, chunks maiores)

# 3. Processing Strategy
# Sequential (atual): Simples, evita rate limiting
# Parallel (futuro): 2-3x faster, requer throttling
```

---

## Segurança

### **Considerações Atuais**

1. **API Key Protection:**
   - ✅ `.env` gitignored
   - ✅ Nunca exposta ao cliente
   - ⚠️ TODO: Encryption at rest

2. **File Upload:**
   - ✅ Multer validation (mime type)
   - ⚠️ TODO: File size limit enforcement
   - ⚠️ TODO: Virus scanning

3. **LGPD Compliance:**
   - ✅ Local engine: Dados não saem
   - ⚠️ Groq engine: Disclosure necessário

---

### **Melhorias de Segurança**

```javascript
// 1. Rate Limiting
const rateLimit = require('express-rate-limit');
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 min
  max: 100 // requests
});

// 2. File Size Limit
const upload = multer({
  limits: { fileSize: 100 * 1024 * 1024 }, // 100MB
  fileFilter: (req, file, cb) => {
    if (!file.mimetype.startsWith('audio/')) {
      return cb(new Error('Only audio files allowed'));
    }
    cb(null, true);
  }
});

// 3. Input Sanitization
const sanitize = require('sanitize-filename');
const safeFilename = sanitize(req.file.originalname);
```

---

## Monitoramento

### **Métricas Importantes**

1. **Processing Time:**
   - P50, P95, P99 por engine
   - Por tamanho de arquivo
   
2. **Success Rate:**
   - Taxa de sucesso por engine
   - Razões de falha
   
3. **Resource Usage:**
   - GPU utilization (Local)
   - API quota usage (Groq)
   
4. **Costs:**
   - GPU electricity cost
   - Groq API costs (se ultrapassar free tier)

---

### **Implementação (Futuro)**

```javascript
// Prometheus metrics
const prometheus = require('prom-client');

const transcriptionDuration = new prometheus.Histogram({
  name: 'transcription_duration_seconds',
  help: 'Duration of transcription',
  labelNames: ['engine', 'file_size_bucket']
});

const transcriptionSuccess = new prometheus.Counter({
  name: 'transcription_success_total',
  help: 'Number of successful transcriptions',
  labelNames: ['engine']
});
```

---

## Conclusão

Esta arquitetura oferece:
- ✅ **Flexibilidade**: Múltiplos engines
- ✅ **Performance**: Groq 10x faster que GPU
- ✅ **Reliability**: Fallback automático
- ✅ **Privacy**: Opção local para dados sensíveis
- ✅ **Scalability**: Arquitetura preparada para crescimento

**Next Steps:**
1. Implementar job queue (Bull + Redis)
2. Add monitoring (Prometheus)
3. Containerização (Docker)
4. CI/CD pipeline
5. Automated testing
