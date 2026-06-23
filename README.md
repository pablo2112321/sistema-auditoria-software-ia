#  Plataforma de Auditoría de Software IA

Aplicación web automatizada para la planificación de auditorías de software, impulsada por Inteligencia Artificial y RAG (Retrieval-Augmented Generation). El sistema garantiza el cumplimiento de los estándares internacionales de calidad y evaluación.

##  Arquitectura del Software

El sistema utiliza una arquitectura Cliente-Servidor moderna y desacoplada:

1. **Frontend (Capa de Presentación):** - Construido con **React y Vite**.
   - Interfaz responsiva y accesible estructurada con **Tailwind CSS**.
   - Se comunica asíncronamente con el backend vía API REST.

2. **Backend (Capa de Lógica y API):**
   - Desarrollado en **Python usando FastAPI**.
   - Expone un endpoint `/api/generate-audit-plan` que orquesta la automatización.

3. **Motor de Inteligencia Artificial (RAG):**
   - Integración con **Google Gemini (Flash-Lite / Pro)** mediante la librería **LangChain**.
   - Utiliza **FAISS** como base de datos vectorial en memoria para procesar documentos de contexto normativo (ISO 25040, ISO 12207, ISO 14764).
   - El sistema implementa un modelo de "Degradación Elegante" (Fallback), garantizando la entrega del plan en caso de fallos en la cuota de la API del proveedor de IA.

4. **Automatización y Persistencia:**
   - **Base de Datos Estructurada:** Uso de **SQLite** (`auditorias.db`) para almacenar el historial de requerimientos y planes.
   - **Generación de Archivos:** Automatización nativa con `FPDF` para renderizar y guardar el dictamen oficial en formato PDF en el servidor sin intervención manual.

---

## 🚀 Guía de Ejecución Local

Para ejecutar el software en su máquina, siga estos pasos:

### Prerrequisitos
- Python 3.10 o superior.
- Node.js y npm instalados.
- Una API Key de Google Gemini.

### Paso 1: Configurar el Backend
1. Abra una terminal e ingrese a la carpeta del backend.
2. Cree un entorno virtual y actívelo:
   ```bash
   python -m venv venv
   # En Windows: venv\Scripts\activate