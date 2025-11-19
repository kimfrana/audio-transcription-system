import express from "express";
import multer from "multer";
import { spawn } from "child_process";
import fs from "fs";
import { TRANSCRIPTION_ENGINE, GROQ_API_KEY, GROQ_MAX_FILE_SIZE_MB } from "./config.js";

const app = express();
const upload = multer({ dest: "uploads/" });

// 🎯 Router: escolhe engine baseado em config
function getTranscriberConfig(filePath) {
  const fileSizeMB = fs.statSync(filePath).size / (1024 * 1024);
  
  // Se configurado para Groq
  if (TRANSCRIPTION_ENGINE === 'groq') {
    if (!GROQ_API_KEY) {
      console.log(`⚠️ GROQ_API_KEY não configurada. Usando engine local.`);
      return { engine: 'local', script: 'transcriber.py', args: [filePath] };
    }
    
    // Se arquivo > 25MB, usa Groq com chunking automático
    if (fileSizeMB > GROQ_MAX_FILE_SIZE_MB) {
      console.log(`📦 Arquivo grande (${fileSizeMB.toFixed(1)}MB). Usando Groq com chunking...`);
      return { engine: 'groq-chunked', script: 'transcriber-groq-chunked.py', args: [filePath, GROQ_API_KEY] };
    }
    
    // Arquivo pequeno, usa Groq normal
    return { engine: 'groq', script: 'transcriber-groq.py', args: [filePath, GROQ_API_KEY] };
  }
  
  // Padrão: local GPU
  return { engine: 'local', script: 'transcriber.py', args: [filePath] };
}

app.post("/transcribe", upload.single("audio"), async (req, res) => {
  const filePath = req.file.path;

  try {
    const config = getTranscriberConfig(filePath);
    console.log(`🎯 Engine: ${config.engine.toUpperCase()}`);
    
    const python = spawn("python", [config.script, ...config.args]);

    let result = "";
    python.stdout.on("data", (data) => {
      result += data.toString();
    });

    python.stderr.on("data", (data) => {
      const lines = data.toString().trim().split('\n');
      lines.forEach(line => {
        if (!line) return;
        try {
          const progressData = JSON.parse(line);
          if (progressData.type === "progress") {
            // Suporta dois formatos de progresso
            if (progressData.elapsed !== undefined) {
              // Engine local (GPU)
              console.log(
                `🔄 Progresso: ${progressData.progress}% | ` +
                `Decorrido: ${progressData.elapsed}s | ` +
                `Restante: ${progressData.remaining}s`
              );
            } else if (progressData.message) {
              // Groq chunked
              console.log(`🔄 ${progressData.message} (${progressData.progress}%)`);
            }
          } else if (progressData.type === "info") {
            console.log(`ℹ️ ${progressData.message}`);
          } else if (progressData.type === "error") {
            console.error(`❌ ${progressData.message}`);
          }
        } catch {
          // Só exibe se não for JSON
          console.error("Python:", line);
        }
      });
    });

    python.on("close", (code) => {
      fs.unlinkSync(filePath); // remove arquivo temporário
      if (code === 0) {
        console.log("✅ Transcrição concluída!");
        res.json({ text: result.trim(), engine: config.engine });
      } else {
        console.error(`❌ Erro no processo (code ${code})`);
        res.status(500).json({ error: "Erro ao transcrever áudio", code });
      }
    });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: "Erro ao transcrever áudio" });
  }
});

app.listen(3000, () => {
  console.log("✅ Servidor rodando em http://localhost:3000");
});
