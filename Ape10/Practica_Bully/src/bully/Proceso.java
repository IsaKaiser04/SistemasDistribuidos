package bully;

public class Proceso {
    private final int id;
    private boolean activo;
    private boolean esCoordinador;

    public Proceso(int id) {
        this.id = id;
        this.activo = true;
        this.esCoordinador = false;
    }

    public int getId() { return id; }
    public boolean isActivo() { return activo; }
    public void setActivo(boolean activo) { this.activo = activo; }
    public boolean isCoordinador() { return esCoordinador; }
    public void setCoordinador(boolean esCoordinador) { this.esCoordinador = esCoordinador; }

    /**
     * Envía un mensaje a otro proceso.
     * Devuelve true si el destino lo recibió (estaba activo), false si no.
     */
    public boolean enviarMensaje(Proceso destino, String tipo, String detalle) {
        String linea = String.format("P%d -> P%d : %s%s",
                id, destino.getId(), tipo,
                (detalle == null || detalle.isEmpty()) ? "" : " (" + detalle + ")");
        System.out.println(linea);

        // Si el destino está inactivo, el mensaje se pierde (falla simulada)
        if (!destino.isActivo()) {
            System.out.println("   [!] P" + destino.getId() + " no responde (inactivo)");
            return false;
        }
        return true;
    }

    @Override
    public String toString() {
        String estado = activo ? "ACTIVO" : "INACTIVO";
        String rol = esCoordinador ? ", COORDINADOR" : "";
        return "P" + id + " [" + estado + rol + "]";
    }
}