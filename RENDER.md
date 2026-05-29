# Publicar no Render (recomendado)

## Passo 1: Criar conta
https://render.com → "Get Started"

## Passo 2: Enviar código pro GitHub
```bash
cd salgateria_web
git init
git add .
git commit -m "Salgateria App"
# Cria um repositório no GitHub e roda:
git remote add origin https://github.com/SEU-USUARIO/salgateria.git
git push -u origin main
```

## Passo 3: Criar Web Service no Render
1. Dashboard → "New +" → "Web Service"
2. Conecte seu GitHub e selecione o repositório
3. Preencha:
   - **Name**: `salgateria`
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn -w 4 -b 0.0.0.0:5000 app:app`
   - **Plan**: `Starter` (US$ 7/mês)

4. Em **Advanced** → "Add Disk":
   - Name: `salgateria-data`
   - Mount Path: `/var/data`
   - Size: `1 GB` (US$ 0,10/GB)

5. Em **Environment Variables**:
   - `SALGATERIA_DATA` = `/var/data`

6. Clique "Create Web Service"

## Pronto! 🎉
Seu app estará em `https://salgateria.onrender.com`  
O banco SQLite fica salvo no disco persistente.

## Se quiser plano grátis (sem persistência)
Mude o Start Command para:
```
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```
⚠️ Mas o banco será resetado a cada restart/deploy.

## Subir atualizações
```bash
git add . && git commit -m "atualizacao" && git push
```
Render faz deploy automático.
