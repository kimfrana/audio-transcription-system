import sys
import io
import json
import os
from groq import Groq

# Configura a saída padrão para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# python transcriber-groq.py <audio_path> <groq_api_key>
if len(sys.argv) < 3:
    print("Usage: python transcriber-groq.py <audio_path> <groq_api_key>")
    sys.exit(1)

audio_path = sys.argv[1]
api_key = sys.argv[2]

print(json.dumps({"type": "info", "message": "🚀 Usando Groq API (ultra rápido)..."}), file=sys.stderr, flush=True)

try:
    # Inicializa cliente Groq
    client = Groq(api_key=api_key)
    
    # Verifica tamanho do arquivo
    file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)
    print(json.dumps({"type": "info", "message": f"Arquivo: {file_size_mb:.1f}MB"}), file=sys.stderr, flush=True)
    
    if file_size_mb > 25:
        print(json.dumps({"type": "error", "message": "Arquivo muito grande (>25MB). Use engine local."}), file=sys.stderr, flush=True)
        sys.exit(1)
    
    print(json.dumps({"type": "info", "message": "Enviando para Groq API..."}), file=sys.stderr, flush=True)
    
    # Abre arquivo de áudio
    with open(audio_path, "rb") as audio_file:
        # Chama API Groq
        transcription = client.audio.transcriptions.create(
            file=(audio_path, audio_file.read()),
            model="whisper-large-v3",
            prompt="Reunião de condomínio em português brasileiro. Assuntos: administração, finanças, manutenção, decisões.",
            response_format="json",
            language="pt",
            temperature=0.0
        )
    
    print(json.dumps({"type": "info", "message": "✅ Transcrição concluída!"}), file=sys.stderr, flush=True)
    
    # Retorna resultado
    print(transcription.text)
    
except Exception as e:
    print(json.dumps({"type": "error", "message": f"Erro Groq API: {str(e)}"}), file=sys.stderr, flush=True)
    sys.exit(1)
