import java.util.LinkedHashMap;
import java.util.Map;

public class GameService {

    public static class Game {
        public final String name;
        public final int price;
        public final boolean released;
        public int sales;

        public Game(String name, int price, boolean released) {
            this.name = name;
            this.price = price;
            this.released = released;
            this.sales = 0;
        }

        public String toJson() {
            return "{\"name\":\"" + name + "\",\"price\":" + price
                    + ",\"released\":" + released + ",\"sales\":" + sales + "}";
        }
    }

    private final Map<Integer, Game> games = new LinkedHashMap<>();

    public GameService() {
        games.put(1, new Game("Elden Ring", 60, true));
        games.put(2, new Game("FIFA 25", 50, true));
        games.put(3, new Game("GTA 7", 70, false));
    }

    public synchronized String getAllJson() {
        StringBuilder sb = new StringBuilder("{");
        boolean first = true;
        for (Map.Entry<Integer, Game> entry : games.entrySet()) {
            if (!first) {
                sb.append(",");
            }
            sb.append("\"").append(entry.getKey()).append("\":").append(entry.getValue().toJson());
            first = false;
        }
        return sb.append("}").toString();
    }

    public synchronized String getByIdJson(int gameId) {
        Game game = games.get(gameId);
        if (game == null) {
            return null;
        }
        return game.toJson();
    }

    public synchronized boolean sell(int gameId) {
        Game game = games.get(gameId);
        if (game == null) {
            return false;
        }
        game.sales += 1;
        return true;
    }
}
