package bully;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Parte 4: repite la elección con distintas cantidades de procesos.
 * En todos los casos falla el proceso de mayor ID y P2 inicia la elección.
 */
public class ComparacionProcesos {

    private static final int[] CANTIDADES = {5, 10, 20, 50};
    private static final int REPETICIONES = 2000;

    private static final PrintStream CONSOLA = System.out;
    private static final ByteArrayOutputStream SALIDA = new ByteArrayOutputStream();

    public static void main(String[] args) {
        // La salida de cada elección se guarda en memoria para no medir el tiempo de la terminal
        System.setOut(new PrintStream(SALIDA));

        // Primeras vueltas sin medir, mientras Java termina de cargar y optimizar el código
        for (int i = 0; i < REPETICIONES; i++) {
            for (int n : CANTIDADES) ejecutar(n);
        }

        CONSOLA.printf("%-9s %-12s %-11s %-9s %-4s %-12s %-6s %s%n", "Procesos", "Coordinador",
                "Elecciones", "ELECTION", "OK", "COORDINATOR", "Total", "Tiempo mediano (us)");
        for (int n : CANTIDADES) {
            long[] tiempos = new long[REPETICIONES];
            Resultado r = null;
            for (int i = 0; i < REPETICIONES; i++) {
                r = ejecutar(n);
                tiempos[i] = r.nanos;
            }
            Arrays.sort(tiempos);
            CONSOLA.printf("%-9d %-12s %-11d %-9d %-4d %-12d %-6d %.1f%n", n, "P" + r.coordinador,
                    r.elecciones, r.election, r.ok, r.coordinator,
                    r.election + r.ok + r.coordinator, tiempos[REPETICIONES / 2] / 1000.0);
        }
    }

    private static Resultado ejecutar(int n) {
        List<Proceso> procesos = new ArrayList<>();
        for (int i = 1; i <= n; i++) procesos.add(new Proceso(i));
        procesos.get(n - 1).setActivo(false);
        AlgoritmoBully bully = new AlgoritmoBully(procesos);
        SALIDA.reset();

        Resultado r = new Resultado();
        long inicio = System.nanoTime();
        Proceso nuevo = bully.iniciarEleccion(procesos.get(1));
        r.nanos = System.nanoTime() - inicio;

        r.coordinador = nuevo.getId();
        r.elecciones = SALIDA.toString().split("=== INICIO DE", -1).length - 1;
        // Solo se cuentan mensajes entre dos procesos: no la línea "TODOS" ni las de "(sin respuesta)"
        for (String linea : bully.getRegistroMensajes()) {
            if (linea.contains(" : ELECTION")) r.election++;
            else if (linea.contains(" : OK")) r.ok++;
            else if (linea.contains(" : COORDINATOR") && !linea.contains("-> TODOS")) r.coordinator++;
        }
        return r;
    }

    private static class Resultado {
        int coordinador, elecciones, election, ok, coordinator;
        long nanos;
    }
}
