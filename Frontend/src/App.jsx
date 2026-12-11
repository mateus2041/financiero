import React, { lazy, Suspense, useEffect } from "react";
import { Navigate, Routes, Route, useLocation } from "react-router-dom";

const Inicio = lazy(() => import("./pages/inicio"));
const Login = lazy(() => import("./pages/login"));
const Registro = lazy(() => import("./pages/registro"));
const Cuenta = lazy(() => import("./pages/cuenta"));
const Transferencias = lazy(() => import("./pages/transferencias"));
const Certificado = lazy(() => import("./pages/certificado"));
const Ajustes = lazy(() => import("./pages/ajustes"));
const Recuperacion = lazy(() => import("./pages/recuperacion"));
const Corriente = lazy(() => import("./pages/corriente"));
const Historial = lazy(() => import("./pages/historial"));
const Reporte = lazy(() => import("./pages/reporte"));
const VerificacionIdentidad = lazy(() => import("./pages/VerificacionIdentidad"));
const AsesorBancario = lazy(() => import("./pages/AsesorBancario"));
const ChatIA = lazy(() => import("./pages/ChatIA"));
const Administradores = lazy(() => import("./pages/Administradores"));
const ListaCuentas = lazy(() => import("./pages/ListaCuentas"));
const ListaUsuarios = lazy(() => import("./pages/Listausuarios"));
const TransferenciasScr = lazy(() => import("./pages/transferenciascr"));
const Notificaciones = lazy(() => import("./pages/notificaiones"));
const Mensajes = lazy(() => import("./pages/mensaje-Admin"));
const DesbloquearTarjeta = lazy(() => import("./pages/desbloquearTarjeta"));
const TarjetasUsuario = lazy(() => import("./pages/trageta"));
const ListaAsesores = lazy(() => import("./pages/Listaasesores"));

function App() {
  const location = useLocation();

  useEffect(() => {
    if (location.pathname !== "/cuenta") return;

    try {
      sessionStorage.removeItem("ultimo_mensaje_asistente");
    } catch (error) {
      console.error("No fue posible reiniciar la conversación del asistente:", error);
    }
  }, [location.pathname]);

  return (
    <Suspense fallback={<p role="status">Cargando...</p>}>
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/inicio" element={<Inicio />} />

        <Route path="/login" element={<Login />} />

        <Route path="/registro" element={<Registro />} />

        <Route path="/cuenta" element={<Cuenta />} />

        <Route
          path="/transferencias"
          element={<Transferencias />}
        />

        <Route
          path="/corriente"
          element={<Corriente />}
        />

        <Route
          path="/certificado"
          element={<Certificado />}
        />

        <Route
          path="/recuperacion"
          element={<Recuperacion />}
        />

        <Route
          path="/ajustes"
          element={<Ajustes />}
        />

        <Route
          path="/historial"
          element={<Historial />}
        />

        <Route
          path="/reporte"
          element={<Reporte />}
        />

        <Route
          path="/verificacion-identidad"
          element={<VerificacionIdentidad />}
        />

        <Route
          path="/asesor-bancario"
          element={<AsesorBancario />}
        />

        <Route
          path="/AsesorBancario"
          element={<Navigate to="/asesor-bancario" replace />}
        />

        <Route
          path="/asesorbancario"
          element={<Navigate to="/asesor-bancario" replace />}
        />

        <Route
          path="/ChatIA"
          element={<ChatIA />}
        />

        <Route
          path="/administradores"
          element={<Administradores />}
        />

        <Route
          path="/administrador"
          element={<Navigate to="/administradores" replace />}
        />

        <Route
          path="/Administradores"
          element={<Navigate to="/administradores" replace />}
        />

        <Route
          path="/lista-cuentas"
          element={<ListaCuentas />}
        />

        <Route
          path="/lista-usuarios"
          element={<ListaUsuarios />}
        />

        <Route
          path="/transferencias-scr"
          element={<TransferenciasScr />}
        />

        <Route
          path="/transferenciascr"
          element={<TransferenciasScr />}
        />

        <Route
          path="/notificaciones"
          element={<Notificaciones />}
        />

        <Route
          path="/notoficaciones"
          element={<Navigate to="/notificaciones" replace />}
        />

        <Route
          path="/mensajes"
          element={<Mensajes />}
        />

        <Route
          path="/mensaje-Admin"
          element={<Navigate to="/mensajes" replace />}
        />

        <Route
          path="/desbloquear-cuenta"
          element={<DesbloquearTarjeta />}
        />

        <Route
          path="/trageta"
          element={<Navigate to="/tarjetas" replace />}
        />

        <Route
          path="/tarjetas"
          element={<TarjetasUsuario />}
        />

        <Route
          path="/lista-asesores"
          element={<ListaAsesores />}
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}

export default App;
