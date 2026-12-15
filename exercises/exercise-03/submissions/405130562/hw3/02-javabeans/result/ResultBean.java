package result;

import java.io.Serializable;

public class ResultBean implements Result, Serializable {
    private double score;

    public ResultBean() {}

    public void setScore(double score) {
        GradePolicy.validate(score);
        this.score = score;
    }

    public double getScore() {
        return score;
    }

    public boolean isPassed() {
        return GradePolicy.passed(score);
    }
}
