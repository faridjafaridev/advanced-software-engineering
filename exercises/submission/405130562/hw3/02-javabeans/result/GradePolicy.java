package result;

class GradePolicy {
    static void validate(double score) {
        if (!Double.isFinite(score) || score < 0 || score > 20)
            throw new IllegalArgumentException("Score must be between 0 and 20");
    }

    static boolean passed(double score) {
        return score >= 10;
    }
}
