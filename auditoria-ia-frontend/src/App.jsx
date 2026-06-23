import { useState } from 'react';

function App() {
  const [projectDescription, setProjectDescription] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      // Conectando con tu FastAPI en el puerto 8000
      const response = await fetch('http://127.0.0.1:8000/api/generate-audit-plan', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ project_description: projectDescription }),
      });

      if (!response.ok) {
        throw new Error('Error al conectar con el servidor de auditoría.');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError("No se pudo conectar con el backend. Asegúrate de que el servidor de FastAPI esté corriendo.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-3xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-4xl font-extrabold text-blue-900 mb-2">
            Auditoría de Software con IA
          </h1>
          <p className="text-lg text-gray-600">
            Generador automático basado en ISO 25040, 12207 y 14764
          </p>
        </div>

        <div className="bg-white rounded-lg shadow-xl p-6 mb-8">
          <form onSubmit={handleSubmit}>
            <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
              Descripción del software a auditar:
            </label>
            <textarea
              id="description"
              rows="4"
              className="w-full border border-gray-300 rounded-md p-3 focus:ring-blue-500 focus:border-blue-500"
              placeholder="Ej. Sistema web en Python/Django para gestión de clínicas, requiere revisión de mantención y calidad..."
              value={projectDescription}
              onChange={(e) => setProjectDescription(e.target.value)}
              required
              disabled={isLoading}
            ></textarea>
            
            <button
              type="submit"
              disabled={isLoading}
              className={`mt-4 w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white ${
                isLoading ? 'bg-blue-300 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700'
              } transition-colors`}
            >
              {isLoading ? 'Analizando normativas y generando reporte PDF...' : 'Generar Plan de Auditoría'}
            </button>
          </form>
        </div>

        {error && (
          <div className="bg-red-50 border-l-4 border-red-500 p-4 mb-8 text-red-700 font-semibold shadow-sm">
            <p>{error}</p>
          </div>
        )}

        {result && (
          <div className="bg-white rounded-lg shadow-xl p-6 border-t-4 border-green-500">
            <h2 className="text-2xl font-bold mb-4 text-gray-800">Plan Generado con Éxito</h2>
            <div className="mb-6 flex gap-3">
              <span className="inline-block bg-blue-100 rounded-full px-3 py-1 text-sm font-semibold text-blue-800">
                Método: {result.metodo_usado}
              </span>
              <span className="inline-block bg-green-100 rounded-full px-3 py-1 text-sm font-semibold text-green-800">
                PDF Guardado: {result.pdf_generado}
              </span>
            </div>
            
            <div className="bg-gray-50 p-5 rounded-md whitespace-pre-wrap text-sm text-gray-700 border border-gray-200 shadow-inner">
              {result.plan_auditoria}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;