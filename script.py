# Wrote job - notifier\job_agent.py
import requests
import json
import time
import schedule
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from bs4 import BeautifulSoup
from datetime import datetime
from jobspy import scrape_jobs

# CONFIGURACIÓN
TELEGRAM_TOKEN = "8020643260:AAHMBYzVly_OZmxkznPPRHRivZWANqTf-6E"
CHAT_ID = "8523938998"
USER_EMAIL = "edwinf.aldanaa@gmail.com"

# IMPORTANTE: Cambia esto para activar el correo
EMAIL_SENDER = "TU_CORREO@gmail.com" 
EMAIL_PASSWORD = "TU_APP_PASSWORD"

KEYWORDS = [
    "junior", "desarrollador junior", "ingeniero junior", 
    "python junior", "devops junior", "analista de sistemas junior",
    "soporte tecnico junior", "programador junior"
]
MODALITY = "remoto"
SEEN_FILE = "seen_jobs.json"


def load_seen():
    try:
        with open(SEEN_FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(seen, f)


def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e:
        print(f"Error Telegram: {e}")


def send_email(subject, body):
    if EMAIL_SENDER == "TU_CORREO@gmail.com" or "@" not in EMAIL_SENDER:
        return

    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = USER_EMAIL
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"Correo enviado correctamente a {USER_EMAIL}")
    except Exception as e:
        print(f"Error enviando correo: {e}")


def search_elempleo():
    results = []
    print("Buscando en El Empleo...")
    for kw in KEYWORDS[:4]: # Limitamos para no ser bloqueados
        url = f"https://www.elempleo.com/co/ofertas-empleo/trabajo-{kw.replace(' ', '-')}-modalidad-{MODALITY}"
        try:
            r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(r.text, "html.parser")
            for job in soup.select("article.job-item")[:5]:
                title = job.select_one("h2")
                link = job.select_one("a")
                if title and link:
                    results.append({"title": title.text.strip() + " (El Empleo)", "url": "https://www.elempleo.com" + link["href"]})
        except:
            pass
    return results


def search_computrabajo():
    results = []
    print("Buscando en Computrabajo...")
    for kw in KEYWORDS[:4]:
        url = f"https://www.computrabajo.com.co/ofertas-de-trabajo/?q={kw.replace(' ', '+')}&l=bogota-dc&tp=1&pub=1"
        try:
            r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(r.text, "html.parser")
            for job in soup.select("article")[:5]:
                title_elem = job.select_one("h1 a") or job.select_one("h2 a")
                if title_elem:
                    results.append({
                        "title": title_elem.text.strip() + " (Computrabajo Bogotá)",
                        "url": "https://www.computrabajo.com.co" + title_elem["href"]
                    })
        except:
            pass
    return results


def search_getonbrd():
    results = []
    print("Buscando en GetOnBrd...")
    try:
        r = requests.get("https://www.getonbrd.com/api/jobs?query=junior&remote=true&country=Colombia",
                         timeout=10)
        for job in r.json().get("jobs", [])[:10]:
            results.append({"title": job["title"] + " (GetOnBrd)", "url": "https://www.getonbrd.com" + job["url"]})
    except:
        pass
    return results


def search_premium_sites():
    results = []
    try:
        print("Buscando en LinkedIn e Indeed...")
        # Buscamos términos más generales para traer más resultados
        for kw in ["junior developer", "junior systems", "desarrollador junior"]:
            jobs = scrape_jobs(
                site_name=["linkedin", "indeed"],
                search_term=kw,
                location="Colombia",
                results_wanted=15,
                hours_old=72, # Ampliamos a 72 horas para no perder nada
            )
            
            if not jobs.empty:
                for _, job in jobs.iterrows():
                    # Filtramos por palabra clave o remoto en la descripción si es posible
                    title_lower = job['title'].lower()
                    if "junior" in title_lower or "jr" in title_lower:
                        results.append({
                            "title": f"{job['title']} en {job['company']} ({job['site']})",
                            "url": job['job_url']
                        })
            time.sleep(1)
    except Exception as e:
        print(f"Error en búsqueda premium: {e}")
    return results


def check_jobs():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Iniciando búsqueda de vacantes...")
    seen = load_seen()
    
    all_jobs = search_elempleo() + search_computrabajo() + search_getonbrd() + search_premium_sites()
    
    # Eliminar duplicados de la lista actual
    unique_jobs = {j['url']: j for j in all_jobs}.values()
    
    new = [j for j in unique_jobs if j["url"] not in seen]

    if new:
        msg = f"🚀 *{len(new)} NUEVAS VACANTES ENCONTRADAS* 🚀\n\n"
        email_body = f"Se han encontrado {len(new)} nuevas vacantes:\n\n"
        
        for j in new:
            msg += f"• {j['title']}\n  {j['url']}\n\n"
            email_body += f"- {j['title']}\n  Link: {j['url']}\n\n"
        
        send_telegram(msg)
        send_email(f"Alerta de Empleo: {len(new)} nuevas vacantes", email_body)
        
        print(f"Enviadas {len(new)} notificaciones")
        for j in new: seen.append(j["url"])
        save_seen(seen)
    else:
        print("No se encontraron ofertas nuevas que no hayan sido enviadas antes.")


# Programación basada en afluencia de vacantes
schedule.every().day.at("08:30").do(check_jobs)
schedule.every().day.at("11:30").do(check_jobs)
schedule.every().day.at("14:30").do(check_jobs)
schedule.every().day.at("17:30").do(check_jobs)

if __name__ == "__main__":
    check_jobs()  # Ejecutar al iniciar
    while True:
        schedule.run_pending()
        time.sleep(60)
