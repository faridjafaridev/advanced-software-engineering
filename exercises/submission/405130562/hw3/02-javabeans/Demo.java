import java.beans.Introspector;
import result.Result;
import result.ResultBean;

public class Demo {
    public static void main(String[] args) throws Exception {
        Result student = new ResultBean();
        student.setScore(14);
        System.out.println("Score: " + student.getScore());
        System.out.println("Passed: " + student.isPassed());

        var info = Introspector.getBeanInfo(ResultBean.class, Object.class);
        for (var property : info.getPropertyDescriptors()) {
            System.out.println("Property: " + property.getName());
        }
    }
}
