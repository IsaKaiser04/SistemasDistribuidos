package bully;

import java.util.ArrayList;
import java.util.List;

public class AlgoritmoBully {

    private final List<Proceso> procesos;
    private final List<String> registroMensajes = new ArrayList<>();
    private int contadorMensajes = 0;

    public AlgoritmoBully(List<Proceso> procesos) {
        this.procesos = procesos;
    }

    /** Devuelve el proceso activo con mayor ID, o null si no hay ninguno. */
    public Proceso obtenerMayorActivo() {
        Proceso mayor = null;
        for (Proceso p : procesos) {
            if (p.isActivo() && (mayor == null || p.getId() > mayor.getId())) {
                mayor = p;
            }
        }
        return mayor;
    }

    /** Registra un mensaje en el log y lo imprime. */
    private void log(String origen, String destino, String tipo, String detalle) {
        contadorMensajes++;
        String linea = String.format("[%02d] %s -> %s : %s%s",
                contadorMensajes,
                origen,
                destino,
                tipo,
                (detalle == null || detalle.isEmpty()) ? "" : " (" + detalle + ")");
        registroMensajes.add(linea);
        System.out.println(linea);
    }

    /**
     Ejecuta el Algoritmo Bully desde el proceso iniciador.
     Devuelve el proceso elegido como nuevo coordinador.
     */
    public Proceso iniciarEleccion(Proceso iniciador) {
        System.out.println("\n=== INICIO DE ELECCIÓN (iniciada por P" + iniciador.getId() + ") ===");

        if (!iniciador.isActivo()) {
            System.out.println(
                "P" + iniciador.getId() 
                + " está inactivo, no puede iniciar elección.");
            return null;
        }

        // envio de  ELECTION a todos los procesos con ID superior
        boolean algunoRespondio = false;
        for (Proceso p : procesos) {
            if (p.getId() > iniciador.getId()) {
                log("P" + iniciador.getId(), "P" + p.getId(), "ELECTION", "ID superior detectado");
                if (p.isActivo()) {
                    // Paso 2: el proceso activo responde OK
                    log("P" + p.getId(), "P" + iniciador.getId(), "OK", "estoy activo y soy mayor");
                    algunoRespondio = true;
                } else {
                    log("P" + p.getId(), "P" + iniciador.getId(), "(sin respuesta)", "proceso inactivo");
                }
            }
        }

        // Si nadie con ID superior respondió, el iniciador se proclama coordinador
        if (!algunoRespondio) {
            log("P" + iniciador.getId(), "TODOS", "COORDINATOR", "nadie con ID superior respondió");
            return proclamarCoordinador(iniciador);
        }

        // el de mayor ID activo inicia una nueva elección (recursividad)
        Proceso mayorActivo = obtenerMayorActivo();
        if (mayorActivo == null) {
            System.out.println("No hay procesos activos. No se puede elegir coordinador.");
            return null;
        }

        if (mayorActivo.getId() == iniciador.getId()) {
            // El propio iniciador es el mayor activo: se proclama
            log("P" + iniciador.getId(), "TODOS", "COORDINATOR", "soy el mayor activo");
            return proclamarCoordinador(iniciador);
        }

        // El mayor activo toma el relevo y continúa la elección
        return iniciarEleccion(mayorActivo);
    }

    /**  marca al proceso como único coordinador y anuncia COORDINATOR a todos. */
    private Proceso proclamarCoordinador(Proceso nuevo) {
        // Quitar el rol de coordinador a cualquier otro
        for (Proceso p : procesos) {
            p.setCoordinador(false);
        }
        nuevo.setCoordinador(true);

        // Anuncio COORDINATOR a todos los procesos activos
        for (Proceso p : procesos) {
            if (p != nuevo && p.isActivo()) {
                log("P" + nuevo.getId(), "P" + p.getId(), "COORDINATOR", "nuevo líder elegido");
            }
        }

        System.out.println("\n>>> NUEVO COORDINADOR: P" + nuevo.getId() + " <<<\n");
        return nuevo;
    }

    /** Detecta si el coordinador actual sigue vivo. */
    public boolean detectarFallaCoordinador() {
        Proceso coord = null;
        for (Proceso p : procesos) {
            if (p.isCoordinador()) { coord = p; break; }
        }
        if (coord == null) {
            System.out.println("No hay coordinador definido.");
            return true;
        }
        if (!coord.isActivo()) {
            System.out.println("P" + coord.getId() + " (coordinador) no responde. Falla detectada.");
            return true;
        }
        return false;
    }

    public List<String> getRegistroMensajes() { return registroMensajes; }
    public int getContadorMensajes() { return contadorMensajes; }
}