# 🚀 Guia Rápido - Como Trocar de Engine

## 📝 Situação Atual
✅ **Dual Engine implementado!**
- Engine LOCAL (GPU) ← **Ativo por padrão**
- Engine GROQ (API) ← Pronto para usar

---

## 🎯 Como usar ENGINE LOCAL (GPU)?

**Já está ativo!** É o padrão.

```bash
# Apenas inicie o servidor
npm start

# Faça a transcrição
curl -X POST http://localhost:3000/transcribe -F "audio=@reuniao.mp3"
```

**Características:**
- ⏱️ ~10-12 min (40 min de áudio)
- 🔒 100% privado
- 💰 R$ 0
- ∞ Sem limite de tamanho

---

## ⚡ Como usar ENGINE GROQ (API)?

### **Passo 1: Obter API Key**

1. Acesse: https://console.groq.com/keys
2. Clique em "Sign Up" (grátis)
3. Clique em "Create API Key"
4. Copie a chave (começa com `gsk_...`)

### **Passo 2: Configurar**

Edite o arquivo `.env`:

```env
TRANSCRIPTION_ENGINE=groq
GROQ_API_KEY=gsk_sua_chave_aqui_cole_aqui
```

### **Passo 3: Reiniciar servidor**

```bash
npm start
```

### **Passo 4: Testar**

```bash
curl -X POST http://localhost:3000/transcribe -F "audio=@reuniao.mp3"
```

**Velocidade esperada:** ~1 minuto! 🚀

**Características:**
- ⚡ ~1 min (40 min de áudio)
- 🌐 Cloud (dados vão para Groq)
- 💰 R$ 0 (14.400 req/dia grátis)
- 📦 Max 25MB por arquivo

---

## 🔄 Como voltar para GPU LOCAL?

Edite `.env`:

```env
TRANSCRIPTION_ENGINE=local
# GROQ_API_KEY=... (pode deixar comentado)
```

Reinicie:
```bash
npm start
```

---

## 🛡️ Fallback Automático

Sistema **automaticamente usa GPU local** se:
- ✅ Arquivo > 25MB (Groq não suporta)
- ✅ API key inválida ou vazia
- ✅ Groq indisponível

**Você não precisa fazer nada!** O sistema escolhe o melhor engine.

---

## 📊 Comparação Rápida

| Situação | Engine Recomendado |
|----------|-------------------|
| Ata confidencial | 🖥️ **LOCAL** |
| Precisa de velocidade | ⚡ **GROQ** |
| Arquivo > 25MB | 🖥️ **LOCAL** (único que funciona) |
| Teste/desenvolvimento | ⚡ **GROQ** (mais rápido) |
| Sem internet | 🖥️ **LOCAL** |

---

## 🎬 Exemplo Completo

### **Teste com GPU LOCAL:**
```bash
# 1. Configure
echo "TRANSCRIPTION_ENGINE=local" > .env

# 2. Inicie
npm start

# 3. Transcreva (em outro terminal)
curl -X POST http://localhost:3000/transcribe -F "audio=@reuniao.mp3"

# Resultado: ~10 min
```

### **Teste com GROQ API:**
```bash
# 1. Configure (substitua pela sua chave)
echo "TRANSCRIPTION_ENGINE=groq
GROQ_API_KEY=gsk_sua_chave_aqui" > .env

# 2. Inicie
npm start

# 3. Transcreva
curl -X POST http://localhost:3000/transcribe -F "audio=@reuniao.mp3"

# Resultado: ~1 min 🚀
```

---

## ❓ FAQ

**Q: Posso usar os dois engines?**
A: Sim! Mude `.env` quando quiser. O código não se mistura.

**Q: Qual é mais preciso?**
A: Ambos usam Whisper. Qualidade idêntica (⭐⭐⭐⭐⭐).

**Q: Groq é realmente grátis?**
A: Sim! 14.400 requisições/dia. Você usa ~2/dia = infinitamente grátis.

**Q: E se minha chave Groq expirar?**
A: Sistema volta automaticamente para GPU local.

---

Pronto! Agora você tem **2 engines funcionando separadamente** sem misturar código! 🎉
