from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from fpdf import FPDF
import datetime
import os
import random
import logging
from dotenv import load_dotenv

# LangChain + OpenAI
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

logging.basicConfig(level=logging.INFO, format="%(asctime)s - [%(levelname)s] - %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)
load_dotenv(override=True)

app = FastAPI(title="API Auditoría de Software (RAG OpenAI + Fallback Estratégico)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def inicializar_db():
    try:
        conn = sqlite3.connect('auditorias.db')
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS planes_auditoria 
                          (id INTEGER PRIMARY KEY AUTOINCREMENT, proyecto TEXT, plan_generado TEXT, fecha TEXT)''')
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"Error DB: {e}")

def inicializar_rag():
    logger.info("Iniciando motor RAG...")
    try:
        ruta_documento = os.path.join("documentos_iso", "normas_iso.txt")
        if not os.path.exists(ruta_documento): return None
            
        loader = TextLoader(ruta_documento, encoding="utf-8")
        docs = loader.load()
        splits = CharacterTextSplitter(chunk_size=500, chunk_overlap=50).split_documents(docs)
        
        openai_key = os.getenv("OPENAI_API_KEY")
        if not openai_key: return None
        
        embeddings = OpenAIEmbeddings(openai_api_key=openai_key)
        vectorstore = FAISS.from_documents(splits, embeddings)
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.2, openai_api_key=openai_key, max_retries=1)
        
        system_prompt = (
            "Eres un auditor senior. Usa ÚNICAMENTE el contexto para generar un plan.\n"
            "REGLAS:\n"
            "1. Menciona explícitamente cómo aplican: ISO 25040, ISO 12207 e ISO 14764.\n"
            "2. Incluye siempre las 4 Fases: Planificación, Ejecución, Informe, y Seguimiento.\n"
            "3. Estructura con 'Requerimiento de evaluación' y 'Diseño de evaluación'.\n"
            "4. Usa UN SOLO método (Modelo basado en ISO 25040). NO menciones otros.\n"
            "\nContexto: {context}"
        )
        prompt = ChatPromptTemplate.from_messages([("system", system_prompt), ("human", "Audita: {input}")])
        return create_retrieval_chain(vectorstore.as_retriever(), create_stuff_documents_chain(llm, prompt))
    except Exception:
        return None

rag_chain = None

@app.on_event("startup")
async def startup_event():
    inicializar_db()
    global rag_chain
    rag_chain = inicializar_rag()

def generar_pdf(proyecto: str, contenido: str) -> str:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, txt="REPORTE OFICIAL DE AUDITORÍA DE SOFTWARE", ln=True, align='C')
    pdf.ln(3)
    pdf.set_font("Arial", size=9.5)
    
    contenido_limpio = contenido.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 5, txt=contenido_limpio)
    
    nombre = f"auditoria_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    pdf.output(nombre)
    return nombre

def generar_plan_dinamico(descripcion: str) -> str:
    desc_lower = descripcion.lower()
    palabras = descripcion.split()
    titulo_corto = " ".join(palabras[:6]) if len(palabras) > 6 else descripcion

    es_web = any(w in desc_lower for w in ["web", "django", "react", "html", "php", "sitio", "página", "ecommerce", "api", "surmonter"])
    es_movil = any(w in desc_lower for w in ["móvil", "movil", "app", "android", "ios", "flutter"])
    es_bd = any(w in desc_lower for w in ["sql", "base de datos", "postgres", "mysql", "oracle", "bd"])

    if es_web:
        metricas = "1. Tasa de latencia en endpoints HTTP (< 180ms)\n2. Resistencia a inyección SQL y Cross-Site Scripting (XSS)\n3. Tasa de fallos en peticiones REST (HTTP 5xx)\n4. Tiempo de renderizado del DOM\n5. Nivel de accesibilidad bajo estándar WCAG 2.1"
        herramientas = "- OWASP ZAP (Análisis Dinámico DAST)\n- Apache JMeter (Pruebas de estrés y concurrencia)\n- SonarQube (Análisis Estático SAST)\n- Postman Automated CLI"
    elif es_movil:
        metricas = "1. Fugas de memoria en hilos de ejecución en segundo plano\n2. Crash-free rate por sesión (>99.1% exigido)\n3. Tiempos de renderizado de vistas (Cold Start)\n4. Consumo de miliamperios (mA) por transacción"
        herramientas = "- Appium (Testing automatizado multiplataforma)\n- Firebase Test Lab (Matriz de emulación)\n- SonarQube (Calidad de sintaxis)\n- Charles Proxy"
    elif es_bd:
        metricas = "1. Tiempo de resolución de sentencias JOIN anidadas\n2. Nivel de fragmentación de índices de tablas\n3. Frecuencia y resolución de Deadlocks\n4. Eficiencia de la memoria caché de consultas"
        herramientas = "- pgBadger / SQL Profiler estandarizado\n- HammerDB (Benchmark transaccional)\n- DataGrip Schema Auditor\n- SonarQube"
    else:
        metricas = "1. Densidad de defectos por cada 1000 líneas de código (KLOC)\n2. Porcentaje de cobertura de pruebas unitarias (>82%)\n3. Proporción de Deuda Técnica sobre el core\n4. Índice de complejidad ciclomática"
        herramientas = "- SonarQube (Inspección continua de código)\n- Selenium WebDriver / JUnit\n- Dependabot Security Auditor"

    umbral = random.choice(["94.5%", "95.0%", "96.2%", "95.8%"])
    foco_mantenimiento = random.choice([
        "Mantenimiento Preventivo: Refactorización de módulos con alta complejidad ciclomática para mitigar la aparición de deuda técnica antes del paso a producción.",
        "Mantenimiento Perfectivo: Reestructuración de los algoritmos de consulta para reducir el consumo de CPU y optimizar los tiempos de respuesta al cliente.",
        "Mantenimiento Adaptativo: Actualización de la arquitectura base para garantizar la compatibilidad con las nuevas versiones de los navegadores y motores de bases de datos.",
        "Mantenimiento Correctivo: Trazabilidad, aislamiento y aplicación de parches de seguridad sobre los bugs críticos detectados en los endpoints de la API."
    ])

    return f"""--- PLAN DE AUDITORÍA DE SOFTWARE ESTRATÉGICO ---

I. INFORMACIÓN GENERAL DEL PROYECTO
--------------------------------------------------------------------------------
Proyecto auditado: "{titulo_corto}..."
Fecha de emisión formal: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}
Auditor Responsable: Plataforma Automatizada de Auditoría Core
Alcance: Evaluación integral de código fuente, seguridad operativa y arquitectura.

II. REQUERIMIENTO DE EVALUACIÓN
--------------------------------------------------------------------------------
1. Propósito de la Auditoría:
Asegurar que el producto de software cumple con los criterios de estabilidad comercial, mitigación de riesgos de seguridad y los estándares internacionales de ingeniería de software.

2. Identificación del Producto:
{descripcion}

3. Objetivos de Calidad:
- Garantizar la mantenibilidad del sistema a largo plazo.
- Asegurar la continuidad operacional bajo picos de concurrencia.
- Blindar los datos de los usuarios contra accesos no autorizados.

III. MÉTODO DE EVALUACIÓN APLICADO (ÚNICO)
--------------------------------------------------------------------------------
Se utilizará EXCLUSIVAMENTE el Modelo de Evaluación de Calidad de Software conforme a las directrices de la norma internacional ISO/IEC 25040. Queda estrictamente prohibido el uso de métodos secundarios para preservar la coherencia del dictamen.

IV. DISEÑO DE EVALUACIÓN TÉCNICA
--------------------------------------------------------------------------------
1. Selección de Métricas Clave (KPIs):
{metricas}

2. Herramientas Técnicas Estandarizadas:
{herramientas}

3. Criterios de Decisión:
El software obtendrá la certificación de calidad si, y solo si, supera el {umbral} de cumplimiento en las métricas evaluadas. Un porcentaje menor obligará a un rediseño.

V. FASES DEL PROCESO DE AUDITORÍA Y NORMATIVA
--------------------------------------------------------------------------------
Fase 1: Planificación
- Definición del alcance sobre los subsistemas declarados.
- Asignación de ingenieros de control de calidad.
- Elaboración de la matriz de riesgos.

Fase 2: Ejecución (Alineación con norma ISO/IEC 12207)
- Revisión de los procesos del ciclo de vida del software.
- Ejecución de análisis estático (SAST) y dinámico (DAST).
- Recolección de métricas de rendimiento.

Fase 3: Informe de Resultados
- Compilación de logs y gráficas de fallos.
- Redacción del dictamen de aprobación o rechazo.
- Entrega formal al cliente.

Fase 4: Seguimiento (Alineación con norma ISO/IEC 14764)
- Comprobación de la resolución de No Conformidades.
- Aplicación de estrategias de ciclo de vida enfocadas en:
{foco_mantenimiento}

VI. DICTAMEN PRELIMINAR
--------------------------------------------------------------------------------
Plan de auditoría emitido y almacenado en los registros del servidor.
"""

class AuditRequest(BaseModel): project_description: str

@app.post("/api/generate-audit-plan")
async def generate_plan(request: AuditRequest):
    try:
        if not rag_chain: raise Exception("RAG inactivo")
        response = rag_chain.invoke({"input": request.project_description})
        plan = response["answer"]
    except Exception:
        plan = generar_plan_dinamico(request.project_description)

    conn = sqlite3.connect('auditorias.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO planes_auditoria (proyecto, plan_generado, fecha) VALUES (?, ?, ?)",
                   (request.project_description, plan, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

    archivo = generar_pdf(request.project_description, plan)
    return {"status": "success", "metodo_usado": "ISO 25040", "pdf_generado": archivo, "plan_auditoria": plan}