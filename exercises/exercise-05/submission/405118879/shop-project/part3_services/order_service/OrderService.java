import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

public class OrderService {
    static final String PRODUCT_URL = "http://127.0.0.1:8001/products/";
    static final HttpClient client = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1).build();
    static final List<String> orders = new ArrayList<>();

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 8002), 0);
        server.createContext("/orders", OrderService::handle);
        server.start();
        System.out.println("Order service: http://127.0.0.1:8002/orders");
    }

    static void handle(HttpExchange ex) throws IOException {
        if (ex.getRequestMethod().equals("GET")) {
            send(ex, 200, "[" + String.join(",", orders) + "]");
            return;
        }
        // POST /orders?product_id=1&quantity=2
        String query = String.valueOf(ex.getRequestURI().getQuery());
        Matcher m = Pattern.compile("product_id=(\\d{1,9})&quantity=(\\d{1,6})").matcher(query);
        if (!ex.getRequestMethod().equals("POST") || !m.matches()) {
            send(ex, 400, "{\"error\":\"Send product_id and quantity\"}");
            return;
        }
        int quantity = Integer.parseInt(m.group(2));
        try {
            HttpRequest request = HttpRequest.newBuilder(URI.create(
                    PRODUCT_URL + m.group(1) + "/reserve?quantity=" + quantity))
                    .POST(HttpRequest.BodyPublishers.noBody()).build();
            HttpResponse<String> res = client.send(request, HttpResponse.BodyHandlers.ofString());
            if (res.statusCode() != 200) {         
                send(ex, res.statusCode(), res.body());
                return;
            }
            Matcher price = Pattern.compile("\"price\":\\s*(\\d+)").matcher(res.body());
            price.find();
            long total = Long.parseLong(price.group(1)) * quantity;
            String order = String.format("{\"order_id\":%d,\"quantity\":%d,\"total\":%d,\"product\":%s}",
                    orders.size() + 1, quantity, total, res.body());
            orders.add(order);
            send(ex, 201, order);
        } catch (IOException | InterruptedException e) {
            send(ex, 503, "{\"error\":\"Product service is not available\"}");
        }
    }

    static void send(HttpExchange ex, int status, String body) throws IOException {
        byte[] data = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        ex.sendResponseHeaders(status, data.length);
        try (OutputStream out = ex.getResponseBody()) { out.write(data); }
    }
}
