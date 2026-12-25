package bully;

import java.util.ArrayList;
import java.util.List;

public class Main {

    public static void main(String[] args) {
        //Crear procesos P1..P5
        List<Proceso> procesos = new ArrayList<>();
        for (int i = 1; i <= 5; i++) {
            procesos.add(new Proceso(i));}

        //P5 como coordinador inicial
        Proceso p5 = procesos.get(4);
        p5.setCoordinador(true);

        System.out.println("=== ESTADO INICIAL ===");
        procesos.forEach(System.out::println);

        AlgoritmoBully bully = new AlgoritmoBully(procesos);

        // desactivacin de el coordinador P5 
        System.out.println("\n=== SIMULANDO FALLA DE P5 ===");
        p5.setActivo(false);
        p5.setCoordinador(false);
        System.out.println("P5 ha sido desactivado.");

        //P2 detecta la falla e inicia la elección
        Proceso p2 = procesos.get(1);
        System.out.println("\nP2 detecta que el coordinador no responde.");
        bully.detectarFallaCoordinador();

        //Ejecutar la elección desde P2
        Proceso nuevoCoordinador = bully.iniciarEleccion(p2);

        //Estado final
        System.out.println("\n=== ESTADO FINAL ===");
        procesos.forEach(System.out::println);
        System.out.println("Nuevo coordinador: P" + (nuevoCoordinador != null ? nuevoCoordinador.getId() : "ninguno"));

        //Resumen para el análisis de la Parte 4
        System.out.println("\n=== RESUMEN DE MENSAJES ===");
        bully.getRegistroMensajes().forEach(System.out::println);
        System.out.println("Total de mensajes: " + bully.getContadorMensajes());
    }
}