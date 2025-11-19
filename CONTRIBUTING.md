# 🤝 Guia de Contribuição

Obrigado por considerar contribuir com este projeto! Este documento fornece diretrizes para contribuições.

---

## 📋 Índice

- [Como Contribuir](#como-contribuir)
- [Reportando Bugs](#reportando-bugs)
- [Sugerindo Features](#sugerindo-features)
- [Processo de Development](#processo-de-development)
- [Padrões de Código](#padrões-de-código)
- [Commits](#commits)
- [Pull Requests](#pull-requests)

---

## Como Contribuir

### 1. Fork o Projeto

```bash
# Clone seu fork
git clone https://github.com/seu-usuario/POC-ATA.git
cd POC-ATA

# Adicione o upstream
git remote add upstream https://github.com/autor-original/POC-ATA.git
```

### 2. Crie uma Branch

```bash
# Crie uma branch para sua feature/fix
git checkout -b feature/nome-da-feature
# ou
git checkout -b fix/nome-do-bug
```

### 3. Faça suas Mudanças

Siga os [padrões de código](#padrões-de-código) e teste suas alterações.

### 4. Commit suas Mudanças

```bash
git add .
git commit -m "feat: adiciona nova feature X"
```

### 5. Push para seu Fork

```bash
git push origin feature/nome-da-feature
```

### 6. Abra um Pull Request

Vá para o repositório original e clique em "New Pull Request".

---

## 🐛 Reportando Bugs

### Antes de Reportar

- Verifique se o bug já foi reportado nas [Issues](../../issues)
- Tente reproduzir o bug na versão mais recente
- Colete informações sobre o ambiente (OS, Node.js version, etc.)

### Template de Bug Report

```markdown
**Descrição do Bug**
Uma descrição clara do problema.

**Como Reproduzir**
Passos para reproduzir:
1. Configure X
2. Execute Y
3. Observe erro Z

**Comportamento Esperado**
O que deveria acontecer.

**Screenshots**
Se aplicável, adicione screenshots.

**Ambiente:**
- OS: [e.g. Windows 11]
- Node.js: [e.g. 18.0.0]
- Python: [e.g. 3.11]
- GPU: [e.g. NVIDIA GTX 1650]

**Logs de Erro**
```
Cole logs relevantes aqui
```
```

---

## 💡 Sugerindo Features

### Template de Feature Request

```markdown
**Descrição da Feature**
Uma descrição clara da funcionalidade proposta.

**Problema que Resolve**
Qual problema esta feature resolve?

**Solução Proposta**
Como você imagina que isso funcione?

**Alternativas Consideradas**
Outras abordagens que você considerou?

**Contexto Adicional**
Qualquer outra informação relevante.
```

---

## 🔧 Processo de Development

### Setup do Ambiente

```bash
# 1. Instale dependências
npm install
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edite .env com suas configurações

# 3. Teste o setup
npm start
```

### Estrutura de Branches

- `main`: Branch de produção (protegida)
- `develop`: Branch de desenvolvimento
- `feature/*`: Novas funcionalidades
- `fix/*`: Correções de bugs
- `docs/*`: Documentação
- `refactor/*`: Refatorações

### Workflow

```
main
  │
  ├─ develop
  │    │
  │    ├─ feature/nova-feature
  │    ├─ fix/correcao-bug
  │    └─ refactor/melhoria-codigo
  │
  └─ hotfix/correcao-urgente
```

---

## 📝 Padrões de Código

### JavaScript/Node.js

#### Style Guide

```javascript
// ✅ BOM - ES6+ features, clear naming
export async function transcribeAudio(filePath) {
  const config = getTranscriberConfig(filePath);
  const result = await processTranscription(config);
  return result;
}

// ❌ RUIM - Callback hell, unclear naming
function t(f, cb) {
  getConf(f, function(c) {
    proc(c, function(r) {
      cb(r);
    });
  });
}
```

#### Convenções

- **Indentação**: 2 espaços
- **Quotes**: Single quotes `'` para strings
- **Semicolons**: Obrigatório
- **Naming**: 
  - `camelCase` para variáveis e funções
  - `PascalCase` para classes
  - `UPPER_CASE` para constantes

#### Exemplo

```javascript
const MAX_FILE_SIZE_MB = 25;

class TranscriptionEngine {
  constructor(config) {
    this.config = config;
  }

  async transcribe(audioFile) {
    // Implementation
  }
}

function getFileSizeMB(filePath) {
  const stats = fs.statSync(filePath);
  return stats.size / (1024 * 1024);
}
```

---

### Python

#### Style Guide (PEP 8)

```python
# ✅ BOM - Clear, PEP 8 compliant
def transcribe_audio_file(file_path: str, model_name: str = "small") -> dict:
    """
    Transcribe audio file using Whisper model.
    
    Args:
        file_path: Path to audio file
        model_name: Whisper model name (default: "small")
    
    Returns:
        Dictionary with transcription results
    """
    model = load_model(model_name)
    result = model.transcribe(file_path)
    return {"transcript": result.text}

# ❌ RUIM - Unclear, não segue PEP 8
def t(f,m="small"):
    return {"t":load_model(m).transcribe(f).text}
```

#### Convenções

- **Indentação**: 4 espaços
- **Line length**: Max 88 caracteres (Black formatter)
- **Naming**:
  - `snake_case` para funções e variáveis
  - `PascalCase` para classes
  - `UPPER_CASE` para constantes
- **Type hints**: Obrigatório para funções públicas
- **Docstrings**: Google style

#### Exemplo

```python
from typing import Optional, Dict, List
import logging

CHUNK_SIZE_MB = 20
logger = logging.getLogger(__name__)

class AudioProcessor:
    """Process audio files for transcription."""
    
    def __init__(self, max_chunk_size_mb: int = CHUNK_SIZE_MB):
        self.max_chunk_size_mb = max_chunk_size_mb
    
    def split_audio(
        self, 
        file_path: str, 
        target_size_mb: Optional[int] = None
    ) -> List[str]:
        """
        Split audio file into chunks.
        
        Args:
            file_path: Path to input audio file
            target_size_mb: Target size for each chunk (default: self.max_chunk_size_mb)
        
        Returns:
            List of chunk file paths
        """
        target_size = target_size_mb or self.max_chunk_size_mb
        logger.info(f"Splitting {file_path} into {target_size}MB chunks")
        # Implementation
        return []
```

---

### Error Handling

#### JavaScript

```javascript
// ✅ BOM - Descriptive errors, proper handling
async function transcribeFile(filePath) {
  try {
    if (!fs.existsSync(filePath)) {
      throw new Error(`File not found: ${filePath}`);
    }
    
    const result = await processTranscription(filePath);
    return result;
  } catch (error) {
    console.error(`Transcription failed: ${error.message}`);
    throw new TranscriptionError(
      `Failed to transcribe ${filePath}`,
      { cause: error }
    );
  }
}
```

#### Python

```python
# ✅ BOM - Specific exceptions, proper logging
def transcribe_with_retry(
    file_path: str, 
    max_retries: int = 3
) -> str:
    """Transcribe with automatic retry on failure."""
    for attempt in range(max_retries):
        try:
            return transcribe_file(file_path)
        except ConnectionError as e:
            if attempt < max_retries - 1:
                logger.warning(f"Retry {attempt + 1}/{max_retries}: {e}")
                time.sleep(2 ** attempt)  # Exponential backoff
            else:
                logger.error(f"All retries failed: {e}")
                raise TranscriptionError(
                    f"Failed after {max_retries} attempts"
                ) from e
```

---

## 💬 Commits

### Conventional Commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/) para mensagens de commit.

#### Formato

```
<type>(<scope>): <subject>

<body>

<footer>
```

#### Types

- `feat`: Nova feature
- `fix`: Correção de bug
- `docs`: Documentação
- `style`: Formatação (não afeta código)
- `refactor`: Refatoração
- `test`: Testes
- `chore`: Manutenção

#### Exemplos

```bash
# Feature
feat(groq): adiciona suporte a chunking automático

Implementa divisão automática de arquivos >25MB para
processamento via Groq API.

Closes #123

# Fix
fix(local): corrige erro de VRAM em GPU 4GB

Reduz compute_type para float16 para evitar OOM.

Fixes #456

# Docs
docs(readme): atualiza instruções de instalação

# Refactor
refactor(config): extrai lógica de routing para função separada
```

---

## 🔀 Pull Requests

### Checklist

Antes de submeter um PR, verifique:

- [ ] Código segue os [padrões](#padrões-de-código)
- [ ] Commits seguem [Conventional Commits](#commits)
- [ ] Testes passam (quando aplicável)
- [ ] Documentação atualizada
- [ ] `.env.example` atualizado (se necessário)
- [ ] CHANGELOG.md atualizado (para features)

### Template de PR

```markdown
## Descrição

Descreva as mudanças neste PR.

## Tipo de Mudança

- [ ] Bug fix (non-breaking change)
- [ ] New feature (non-breaking change)
- [ ] Breaking change (fix ou feature que afeta funcionalidade existente)
- [ ] Documentation update

## Como Testar

1. Configure X
2. Execute Y
3. Verifique Z

## Checklist

- [ ] Código segue style guide
- [ ] Self-review realizado
- [ ] Comentários adicionados em código complexo
- [ ] Documentação atualizada
- [ ] Sem warnings gerados
- [ ] Testes passam

## Screenshots (se aplicável)

## Issues Relacionadas

Closes #123
Related to #456
```

---

## 🧪 Testing

### Executar Testes

```bash
# Node.js tests (futuro)
npm test

# Python tests (futuro)
pytest
```

### Escrever Testes

```javascript
// test/transcription.test.js
import { describe, it, expect } from 'vitest';
import { getTranscriberConfig } from '../config.js';

describe('Smart Router', () => {
  it('should select local engine for large files', () => {
    const config = getTranscriberConfig('large-file.mp3');
    expect(config.script).toBe('transcriber.py');
  });
  
  it('should select groq engine for small files', () => {
    process.env.TRANSCRIPTION_ENGINE = 'groq';
    const config = getTranscriberConfig('small-file.mp3');
    expect(config.script).toBe('transcriber-groq.py');
  });
});
```

---

## 📚 Recursos

### Documentação

- [README.md](README.md) - Visão geral do projeto
- [ARCHITECTURE.md](ARCHITECTURE.md) - Arquitetura técnica
- [SKILLS_SHOWCASE.md](SKILLS_SHOWCASE.md) - Competências demonstradas

### Links Úteis

- [Express.js Documentation](https://expressjs.com/)
- [faster-whisper GitHub](https://github.com/guillaumekln/faster-whisper)
- [Groq API Documentation](https://console.groq.com/docs)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)

---

## 🙏 Reconhecimento

Todos os contribuidores serão reconhecidos no README.md.

---

## ❓ Dúvidas?

Abra uma [Issue](../../issues) ou entre em contato:

- GitHub: [@seu-usuario](https://github.com/seu-usuario)
- Email: seu-email@exemplo.com

---

<div align="center">

**Obrigado por contribuir! 🎉**

</div>
