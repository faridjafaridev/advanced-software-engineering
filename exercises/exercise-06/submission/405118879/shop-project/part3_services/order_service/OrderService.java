
import com.sun.net.httpserver.*;
import java.io.*;
import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.*;

public class OrderService {

    static final String PRODUCT_URL =
            "http://127.0.0.1:8001/products/";

    static final String PAYMENT_URL =
            "http://127.0.0.1:8003/payments";

    static final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(java.time.Duration.ofSeconds(3))
            .build();

    static final List<String> orders = new CopyOnWriteArrayList<>();

    static final AtomicInteger orderCounter = new AtomicInteger(1);

    public static void main(String[] args) throws IOException {

        HttpServer server = HttpServer.create(
                new InetSocketAddress("127.0.0.1", 8002), 0
        );

        server.createContext("/orders", OrderService::handle);

        server.start();

        System.out.println(
                "Order Service: http://127.0.0.1:8002/orders"
        );
    }

    static void handle(HttpExchange ex) throws IOException {

        String method = ex.getRequestMethod();

        if (method.equals("GET")) {
            send(ex, 200, "[" + String.join(",", orders) + "]");
            return;
        }

        if (!method.equals("POST")) {
            send(ex, 405, "{\"error\":\"Method not allowed\"}");
            return;
        }

        Map<String, String> params =
                parseQuery(ex.getRequestURI().getRawQuery());

        int productId;
        int quantity;

        try {
            productId = Integer.parseInt(params.get("product_id"));
            quantity = Integer.parseInt(params.get("quantity"));
        } catch (Exception e) {
            send(ex, 400,
                    "{\"error\":\"product_id and quantity are required\"}");
            return;
        }

        if (productId <= 0 || quantity <= 0) {
            send(ex, 400,
                    "{\"error\":\"Invalid product_id or quantity\"}");
            return;
        }

        boolean simulateFailure =
                Boolean.parseBoolean(params.getOrDefault(
                        "simulate_failure", "false"
                ));

        String orderId = String.format(
                "ORD-%04d", orderCounter.getAndIncrement()
        );

        try {

            // STEP 1: Reserve product

            String reserveUrl = PRODUCT_URL
                    + productId
                    + "/reserve?quantity="
                    + quantity
                    + "&reservation_id="
                    + orderId;

            HttpResponse<String> reserveResponse = post(reserveUrl, "");

            if (reserveResponse.statusCode() != 200) {
                send(ex, reserveResponse.statusCode(),
                        reserveResponse.body());
                return;
            }

            Matcher priceMatcher = Pattern.compile(
                    "\"price\"\\s*:\\s*(\\d+)"
            ).matcher(reserveResponse.body());

            if (!priceMatcher.find()) {
                releaseReservation(orderId);

                send(ex, 502,
                        "{\"error\":\"Invalid product response\"}");
                return;
            }

            long price = Long.parseLong(priceMatcher.group(1));
            long total = price * quantity;

            // STEP 2: Process payment

            String paymentBody = String.format(
                    Locale.ROOT,
                    "{\"order_id\":\"%s\",\"amount\":%d,"
                            + "\"payment_method\":\"simulation\","
                            + "\"simulate_failure\":%s}",
                    orderId, total, simulateFailure
            );

            HttpResponse<String> paymentResponse;

            try {
                HttpRequest paymentRequest = HttpRequest.newBuilder()
                        .uri(URI.create(PAYMENT_URL))
                        .timeout(java.time.Duration.ofSeconds(5))
                        .header("Content-Type", "application/json")
                        .POST(HttpRequest.BodyPublishers.ofString(
                                paymentBody
                        ))
                        .build();

                paymentResponse = client.send(
                        paymentRequest,
                        HttpResponse.BodyHandlers.ofString()
                );

            } catch (IOException e) {

                releaseReservation(orderId);

                send(ex, 503,
                        "{\"error\":\"Payment service is unavailable\"}");
                return;
            }

            if (paymentResponse.statusCode() != 201) {

                releaseReservation(orderId);

                send(ex, 502,
                        "{\"error\":\"Payment request failed\"}");
                return;
            }

            // STEP 3: Check payment result

            boolean paymentSuccessful = Pattern.compile(
                    "\"success\"\\s*:\\s*true"
            ).matcher(paymentResponse.body()).find();

            if (!paymentSuccessful) {

                boolean released = releaseReservation(orderId);

                String order = createOrder(
                        orderId,
                        productId,
                        quantity,
                        total,
                        "payment_failed",
                        paymentResponse.body()
                );

                orders.add(order);

                if (!released) {
                    send(ex, 500,
                            "{\"error\":\"Payment failed but reservation release failed\"}");
                    return;
                }

                send(ex, 402, order);
                return;
            }

            // STEP 4: Commit reservation

            boolean committed = commitReservation(orderId);

            if (!committed) {

                String order = createOrder(
                        orderId,
                        productId,
                        quantity,
                        total,
                        "payment_success_commit_failed",
                        paymentResponse.body()
                );

                orders.add(order);

                send(ex, 500,
                        "{\"error\":\"Payment succeeded but inventory commit failed\"}");
                return;
            }

            // STEP 5: Save successful order

            String order = createOrder(
                    orderId,
                    productId,
                    quantity,
                    total,
                    "paid",
                    paymentResponse.body()
            );

            orders.add(order);

            send(ex, 201, order);

        } catch (InterruptedException e) {

            Thread.currentThread().interrupt();

            releaseReservation(orderId);

            send(ex, 503,
                    "{\"error\":\"Order processing interrupted\"}");
        }
    }

    static HttpResponse<String> post(
            String url, String body
    ) throws IOException, InterruptedException {

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(url))
                .timeout(java.time.Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();

        return client.send(
                request,
                HttpResponse.BodyHandlers.ofString()
        );
    }

    static boolean releaseReservation(String orderId) {

        try {
            String url = PRODUCT_URL
                    + "reservations/"
                    + orderId
                    + "/release";

            return post(url, "").statusCode() == 200;

        } catch (Exception e) {
            return false;
        }
    }

    static boolean commitReservation(String orderId) {

        try {
            String url = PRODUCT_URL
                    + "reservations/"
                    + orderId
                    + "/commit";

            return post(url, "").statusCode() == 200;

        } catch (Exception e) {
            return false;
        }
    }

    static String createOrder(
            String orderId,
            int productId,
            int quantity,
            long total,
            String status,
            String payment
    ) {

        return String.format(
                Locale.ROOT,
                "{\"order_id\":\"%s\",\"product_id\":%d,"
                        + "\"quantity\":%d,\"total\":%d,"
                        + "\"status\":\"%s\",\"payment\":%s}",
                orderId,
                productId,
                quantity,
                total,
                status,
                payment
        );
    }

    static Map<String, String> parseQuery(String query) {

        Map<String, String> result = new HashMap<>();

        if (query == null) {
            return result;
        }

        for (String part : query.split("&")) {

            String[] pair = part.split("=", 2);

            try {
                String key = URLDecoder.decode(
                        pair[0], StandardCharsets.UTF_8
                );

                String value = pair.length > 1
                        ? URLDecoder.decode(
                                pair[1], StandardCharsets.UTF_8
                        )
                        : "";

                result.put(key, value);

            } catch (Exception ignored) {
                // Invalid query parameter
            }
        }

        return result;
    }

    static void send(
            HttpExchange ex,
            int status,
            String body
    ) throws IOException {

        byte[] data = body.getBytes(StandardCharsets.UTF_8);

        ex.getResponseHeaders().set(
                "Content-Type",
                "application/json; charset=utf-8"
        );

        ex.sendResponseHeaders(status, data.length);

        try (OutputStream out = ex.getResponseBody()) {
            out.write(data);
        }
    }
}
