import sys
import io
import json
import os
import subprocess
import tempfile
from groq import Groq

# Configura a saída padrão para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# python transcriber-groq-chunked.py <audio_path> <groq_api_key>
if len(sys.argv) < 3:
    print("Usage: python transcriber-groq-chunked.py <audio_path> <groq_api_key>")
    sys.exit(1)

audio_path = sys.argv[1]
api_key = sys.argv[2]

print(json.dumps({"type": "info", "message": "🚀 Usando Groq API com chunking automático..."}), file=sys.stderr, flush=True)

# Verifica tamanho do arquivo
file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)
print(json.dumps({"type": "info", "message": f"Arquivo: {file_size_mb:.1f}MB"}), file=sys.stderr, flush=True)

# Inicializa cliente Groq
client = Groq(api_key=api_key)

def get_audio_duration(file_path):
    """Obtém duração do áudio em segundos usando ffprobe"""
    try:
        result = subprocess.run([
            'ffprobe', '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1',
            file_path
        ], capture_output=True, text=True, timeout=10)
        return float(result.stdout.strip())
    except:
        return None

def split_audio_by_size(input_path, max_size_mb=20):
    """Divide áudio em chunks de ~20MB (margem de segurança para Groq)"""
    try:
        # Obtém duração total
        total_duration = get_audio_duration(input_path)
        if not total_duration:
            return [input_path]  # Se falhar, retorna arquivo original
        
        # Calcula quantos chunks são necessários
        file_size_mb = os.path.getsize(input_path) / (1024 * 1024)
        num_chunks = int((file_size_mb / max_size_mb) + 0.9999)  # Arredonda para cima
        
        if num_chunks <= 1:
            return [input_path]  # Arquivo já é pequeno
        
        chunk_duration = total_duration / num_chunks
        
        print(json.dumps({
            "type": "info", 
            "message": f"Dividindo em {num_chunks} chunks de ~{chunk_duration/60:.1f} min cada..."
        }), file=sys.stderr, flush=True)
        
        chunks = []
        for i in range(num_chunks):
            start_time = i * chunk_duration
            
            # Cria arquivo temporário para o chunk
            temp_file = tempfile.NamedTemporaryFile(suffix='.mp3', delete=False)
            chunk_path = temp_file.name
            temp_file.close()
            
            # Extrai chunk usando ffmpeg (re-encoda para garantir compatibilidade)
            subprocess.run([
                'ffmpeg', '-i', input_path,
                '-ss', str(start_time),
                '-t', str(chunk_duration),
                '-ar', '16000',  # 16kHz (otimizado para Whisper)
                '-ac', '1',  # Mono
                '-b:a', '64k',  # Bitrate reduzido (economiza tamanho)
                '-y', chunk_path
            ], capture_output=True, timeout=120)
            
            chunk_size = os.path.getsize(chunk_path) / (1024 * 1024)
            print(json.dumps({
                "type": "info",
                "message": f"Chunk {i+1}/{num_chunks}: {chunk_size:.1f}MB"
            }), file=sys.stderr, flush=True)
            
            chunks.append(chunk_path)
        
        return chunks
        
    except Exception as e:
        print(json.dumps({
            "type": "error", 
            "message": f"Erro ao dividir áudio: {str(e)}"
        }), file=sys.stderr, flush=True)
        return [input_path]  # Fallback: retorna original

def transcribe_chunk(chunk_path, chunk_num, total_chunks):
    """Transcreve um chunk individual"""
    try:
        print(json.dumps({
            "type": "progress",
            "message": f"Transcrevendo chunk {chunk_num}/{total_chunks}...",
            "progress": int((chunk_num / total_chunks) * 100)
        }), file=sys.stderr, flush=True)
        
        with open(chunk_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=(chunk_path, audio_file.read()),
                model="whisper-large-v3",
                prompt="Reunião de condomínio em português brasileiro. Continue a transcrição do contexto anterior.",
                response_format="json",
                language="pt",
                temperature=0.0
            )
        
        return transcription.text
        
    except Exception as e:
        print(json.dumps({
            "type": "error",
            "message": f"Erro no chunk {chunk_num}: {str(e)}"
        }), file=sys.stderr, flush=True)
        return ""

try:
    # Divide áudio em chunks
    chunks = split_audio_by_size(audio_path)
    
    # Transcreve cada chunk
    full_transcription = []
    for i, chunk_path in enumerate(chunks, 1):
        text = transcribe_chunk(chunk_path, i, len(chunks))
        if text:
            full_transcription.append(text)
        
        # Remove chunk temporário (se não for o arquivo original)
        if chunk_path != audio_path:
            try:
                os.unlink(chunk_path)
            except:
                pass
    
    print(json.dumps({
        "type": "info",
        "message": "✅ Transcrição concluída!"
    }), file=sys.stderr, flush=True)
    
    # Junta todas as transcrições com espaço entre elas
    final_text = " ".join(full_transcription)
    print(final_text)
    
except Exception as e:
    print(json.dumps({
        "type": "error",
        "message": f"Erro: {str(e)}"
    }), file=sys.stderr, flush=True)
    sys.exit(1)
