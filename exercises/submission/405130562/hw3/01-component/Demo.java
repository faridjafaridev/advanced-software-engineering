import grades.Grades;
import grades.GradeBook;

public class Demo {
    public static void main(String[] args) {
        Grades book = new GradeBook();
        book.add(8);
        book.add(14);
        book.add(18);

        System.out.println("Passed: " + book.count(score -> score >= 10));
        System.out.println("Below 10: " + book.count(score -> score < 10));
    }
}
