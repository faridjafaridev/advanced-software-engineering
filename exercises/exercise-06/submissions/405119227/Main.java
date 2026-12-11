import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;

public class Main {

    static final GameService gameService = new GameService();

    public static void main(String[] args) throws IOException {
        int port = Integer.parseInt(System.getenv().getOrDefault("PORT", "5001"));
        HttpServer server = HttpServer.create(new InetSocketAddress("0.0.0.0", port), 0);
        server.createContext("/", Main::handle);
        server.start();
        System.out.println("Game service running on port " + port);
    }

    static void handle(HttpExchange ex) throws IOException {
        if (!ex.getRequestMethod().equals("GET")) {
            send(ex, 405, "{\"error\":\"method not allowed\"}");
            return;
        }

        String path = ex.getRequestURI().getPath();
        String[] parts = path.split("/"); // "/games/1/sell" -> ["", "games", "1", "sell"]

        if (path.equals("/")) {
            send(ex, 200, "{\"message\":\"game service is running\"}");
        } else if (path.equals("/games")) {
            send(ex, 200, gameService.getAllJson());
        } else if (parts.length == 3 && parts[1].equals("games")) {
            Integer gameId = parseId(parts[2]);
            String game = gameId == null ? null : gameService.getByIdJson(gameId);
            if (game == null) {
                send(ex, 404, "{\"error\":\"game not found\"}");
            } else {
                send(ex, 200, game);
            }
        } else if (parts.length == 4 && parts[1].equals("games") && parts[3].equals("sell")) {
            Integer gameId = parseId(parts[2]);
            if (gameId == null || !gameService.sell(gameId)) {
                send(ex, 404, "{\"error\":\"game not found\"}");
            } else {
                send(ex, 200, "{\"message\":\"sale recorded\"}");
            }
        } else {
            send(ex, 404, "{\"error\":\"not found\"}");
        }
    }

    static Integer parseId(String text) {
        try {
            return Integer.parseInt(text);
        } catch (NumberFormatException e) {
            return null;
        }
    }

    static void send(HttpExchange ex, int status, String json) throws IOException {
        byte[] body = json.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json");
        ex.sendResponseHeaders(status, body.length);
        try (OutputStream os = ex.getResponseBody()) {
            os.write(body);
        }
    }
}
