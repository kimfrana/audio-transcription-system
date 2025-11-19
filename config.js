import dotenv from 'dotenv';

// Carrega variáveis de ambiente do .env
dotenv.config();

// Configuração dos engines de transcrição

// ENGINE: 'local' ou 'groq'
// - local: Usa sua GPU (transcriber.py) - privado, sem custo recorrente
// - groq: Usa Groq API (transcriber-groq.py) - ultra rápido (~1 min), grátis

const TRANSCRIPTION_ENGINE = process.env.TRANSCRIPTION_ENGINE || 'local';

// Groq API Key (obtenha em: https://console.groq.com/keys)
const GROQ_API_KEY = process.env.GROQ_API_KEY || '';

// Limite de tamanho para Groq (25MB max)
const GROQ_MAX_FILE_SIZE_MB = 25;

export { TRANSCRIPTION_ENGINE, GROQ_API_KEY, GROQ_MAX_FILE_SIZE_MB };
