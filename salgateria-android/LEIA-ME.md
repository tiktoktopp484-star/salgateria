# Salgateria - App Android (Play Store)

## Como funciona

O app Android é uma **WebView** que carrega o sistema Flask.
Você precisa de duas coisas:

1. **Servidor rodando 24h** (VPS, Render, ou qualquer hospedagem)
2. **APK** gerado por este projeto do Android Studio

---

## Passo 1: Hospedar o servidor

### Opção A — VPS (Recomendado)
```bash
# Com Docker
docker compose up -d
```
Seu app vai estar em `http://SEU-IP:5000`.  
Coloque um domínio com HTTPS (Cloudflare ou Nginx + Let's Encrypt).

### Opção B — Render (grátis)
1. Crie conta em https://render.com
2. "New Web Service" → conecte ao GitHub
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn -w 4 -b 0.0.0.0:5000 app:app`
5. Adicione variável de ambiente: `SALGATERIA_DATA=/var/data`
6. Pronto! Ganha URL `https://salgateria.onrender.com`

### Opção C — PythonAnywhere
- Plano pago ~$5/mês
- Suporta Flask direto

---

## Passo 2: Configurar o APK

No arquivo `app/src/main/java/com/salgateria/app/MainActivity.java`,  
altere a URL para o seu servidor:

```java
webView.loadUrl("https://SEU-SITE.com");
```

---

## Passo 3: Gerar o APK/AAB

### Com Android Studio
1. Abra a pasta `salgateria-android` no Android Studio
2. Build → Generate Signed Bundle / APK
3. Siga o wizard (crie uma keystore)
4. O arquivo `.aab` gerado é o que publica na Play Store

### Sem Android Studio (linha de comando)
```bash
# Precisa ter Java + Android SDK instalados
export ANDROID_HOME=/caminho/do/sdk
./gradlew assembleRelease
```
O APK vai estar em `app/build/outputs/apk/release/`.

---

## Passo 4: Publicar na Play Store

1. Crie conta de desenvolvedor (US$ 25 única vez)
2. Google Play Console → Novo app
3. Envie o `.aab` gerado
4. Preencha descrição, fotos, categoria (Ferramentas/Negócios)
5. Publique!

---

## Resumo dos arquivos gerados

| Arquivo | Finalidade |
|---------|-----------|
| `Dockerfile` | Container para hospedar |
| `docker-compose.yml` | Subir servidor com 1 comando |
| `salgateria-android/` | Projeto Android Studio (WebView) |
| `dist/Salgateria.exe` | Versão Windows (portátil) |
