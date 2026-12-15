import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import result.ResultBean;

public class ResultService {
    public static void main(String[] args) throws Exception {
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", 8001), 0);
        server.createContext("/result/", request -> {
            if (!request.getRequestMethod().equals("GET")) {
                request.getResponseHeaders().set("Allow", "GET");
                request.sendResponseHeaders(405, -1);
                request.close();
                return;
            }

            int status = 200;
            String json;
            try {
                String path = request.getRequestURI().getPath();
                double score = Double.parseDouble(path.substring("/result/".length()));
                ResultBean student = new ResultBean();
                student.setScore(score);
                json = "{\"passed\":" + student.isPassed() + "}";
            } catch (IllegalArgumentException error) {
                status = 400;
                json = "{\"error\":\"Use a score from 0 to 20\"}";
            }
            byte[] data = json.getBytes(StandardCharsets.UTF_8);
            request.getResponseHeaders().set("Content-Type", "application/json");
            request.sendResponseHeaders(status, data.length);
            request.getResponseBody().write(data);
            request.close();
        });
        server.start();
        System.out.println("Ready: http://127.0.0.1:8001/result/14");
    }
}
