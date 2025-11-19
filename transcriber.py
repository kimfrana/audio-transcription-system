import sys
import io
import json
import time
import warnings
import os

# Adicionar DLLs CUDA ao PATH do sistema
try:
    import site
    user_site = site.getusersitepackages()
    
    # Caminhos possíveis das DLLs CUDA
    cuda_paths = [
        os.path.join(user_site, "nvidia", "cublas", "bin"),
        os.path.join(user_site, "nvidia", "cudnn", "bin"),
        os.path.join(user_site, "nvidia", "cuda_runtime", "bin"),
    ]
    
    for path in cuda_paths:
        if os.path.exists(path):
            os.add_dll_directory(path)
            
except Exception as e:
    pass  # Silenciosamente continuar se não conseguir

# Suprimir avisos de deprecação
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=DeprecationWarning)

from faster_whisper import WhisperModel

# Configura a saída padrão para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Exemplo: python transcriber.py uploads/audio.wav
if len(sys.argv) < 2:
    print("Usage: python transcriber.py <audio_path>")
    sys.exit(1)

audio_path = sys.argv[1]

# 🎵 PRÉ-PROCESSAMENTO: Otimiza áudio com ffmpeg (20-30% mais rápido)
# Converte para 16kHz mono, remove silêncios longos
import subprocess
import tempfile

def preprocess_audio(input_path):
    """Otimiza áudio: 16kHz mono (simples e eficaz)"""
    try:
        # Cria arquivo temporário otimizado
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        output_path = temp_file.name
        temp_file.close()
        
        # ffmpeg simples: apenas 16kHz mono (sem filtros que podem distorcer)
        result = subprocess.run([
            'ffmpeg', '-i', input_path,
            '-ar', '16000',  # 16kHz
            '-ac', '1',      # Mono
            '-y', output_path
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            return output_path
        else:
            return input_path
            
    except Exception as e:
        # Se ffmpeg falhar, usa arquivo original
        return input_path

# Otimiza áudio antes de transcrever
print(json.dumps({"type": "info", "message": "Otimizando áudio..."}), file=sys.stderr, flush=True)
audio_path = preprocess_audio(audio_path)

# 🚀 MODELO SMALL COM GPU - Balanceado velocidade/qualidade
print(json.dumps({"type": "info", "message": "Carregando modelo Whisper Small na GPU..."}), file=sys.stderr, flush=True)
model = WhisperModel(
    "small", 
    download_root="./models", 
    device="cuda", 
    compute_type="float16",  # float16 = melhor qualidade na GPU
    num_workers=2  # Processamento paralelo moderado
)
print(json.dumps({"type": "info", "message": "Modelo carregado! Iniciando transcrição..."}), file=sys.stderr, flush=True)

print(json.dumps({"type": "info", "message": "Iniciando transcrição em português..."}), file=sys.stderr, flush=True)

segments, info = model.transcribe(
    audio_path, 
    beam_size=5,  # Qualidade melhor (mais busca)
    language="pt",  # FORÇA português brasileiro
    task="transcribe",  # Força transcrição (não tradução)
    initial_prompt="Reunião de condomínio em português brasileiro. Assuntos: administração, finanças, manutenção, decisões.",  # Contexto específico de ata
    vad_filter=True,
    vad_parameters=dict(
        min_silence_duration_ms=500,  # Moderado
        threshold=0.3  # Menos agressivo
    ),
    word_timestamps=False,
    condition_on_previous_text=True,
    compression_ratio_threshold=2.4,
    log_prob_threshold=-0.5,  # Mais criterioso
    no_speech_threshold=0.6,
    temperature=0.0  # Determinístico
)

# Duração total do áudio
total_duration = info.duration
start_time = time.time()

transcript = ""
for segment in segments:
    transcript += segment.text
    
    # Calcula progresso
    progress = (segment.end / total_duration) * 100
    elapsed = time.time() - start_time
    
    if progress > 0:
        estimated_total = (elapsed / progress) * 100
        remaining = estimated_total - elapsed
    else:
        remaining = 0
    
    # Envia progresso via stderr
    progress_data = {
        "type": "progress",
        "progress": round(progress, 1),
        "elapsed": round(elapsed, 1),
        "remaining": round(remaining, 1)
    }
    print(json.dumps(progress_data), file=sys.stderr, flush=True)

print(transcript)
