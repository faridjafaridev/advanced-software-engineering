package grades;

import java.util.ArrayList;

public class GradeBook implements Grades {
    private final ArrayList<Integer> scores = new ArrayList<>();

    public void add(int score) {
        if (score < 0 || score > 20)
            throw new IllegalArgumentException("Score must be between 0 and 20");
        scores.add(score);
    }

    public int count(GradeRule rule) {
        int total = 0;
        for (int score : scores) {
            if (rule.matches(score)) total++;
        }
        return total;
    }
}
