# Empacotar a Salgateria

## 1. EXE para Windows

```bash
pip install pyinstaller
python build_exe.py
```

O .exe vai estar em `dist/Salgateria.exe`.  
O banco de dados fica em `C:\Users\SEU_NOME\.salgateria\salgateria.db`.

## 2. Play Store / APK

### Opção A — PWA (mais fácil)
1. Coloque o app num servidor HTTPS (Render, VPS, etc.)
2. O navegador oferece "Instalar" (já tem manifest.json + sw.js)
3. Vira um app-like no celular, sem Play Store

### Opção B — APK com Bubblewrap
```bash
npm install -g @bubblewrap/cli
bubblewrap init --manifest https://SEU-SITE.com/manifest.json
bubblewrap build
```
Gera um APK que pode publicar na Play Store.

### Opção C — Servidor local + WebView (sem internet)
Use o **Expo** ou **Apache Cordova** pra criar um app que abre o servidor Flask embutido (mesma ideia do .exe).

## 3. Hospedar na Web (mensalidade)
- **Render**: plano grátis com banco SQLite (efêmero, precisa de PostgreSQL)
- **PythonAnywhere**: plano pago a ~$5/mês
- **VPS**: R$20-50/mês na Contabo ou DigitalOcean
