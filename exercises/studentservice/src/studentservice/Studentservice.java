package studentservice;

import javax.swing.*;
import java.awt.*;
import java.util.ArrayList;
/*

در این برنامه یک سرویس داریم:

StudentService

این سرویس سه متد ارائه میدهد:

addStudent() — ثبت دانشجو

searchStudent() — جست و جوی دانشجو

getAllStudents() — نمایش تمام دانشجویان

*/
public class Studentservice extends JFrame {

    // اتصال برنامه به سرویس مدیریت دانشجو
    private StudentService service = new StudentService();

    private JTextField txtId = new JTextField();
    private JTextField txtName = new JTextField();
    private JTextField txtMajor = new JTextField();

    private JTextArea output = new JTextArea();

    public Studentservice() {

        setTitle("Student Management System");
        setSize(500, 450);
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setLocationRelativeTo(null);

        // پنل ورود اطلاعات
        JPanel inputPanel = new JPanel(new GridLayout(3, 2, 10, 10));

        inputPanel.add(new JLabel("Student ID:"));
        inputPanel.add(txtId);

        inputPanel.add(new JLabel("Student Name:"));
        inputPanel.add(txtName);

        inputPanel.add(new JLabel("Major:"));
        inputPanel.add(txtMajor);

        // دکمه های برنامه
        JButton btnAdd = new JButton("Add Student");
        JButton btnSearch = new JButton("Search Student");
        JButton btnShow = new JButton("Show All Students");

        JPanel buttonPanel = new JPanel();

        buttonPanel.add(btnAdd);
        buttonPanel.add(btnSearch);
        buttonPanel.add(btnShow);

        // قسمت نمایش خروجی
        output.setEditable(false);
        JScrollPane scroll = new JScrollPane(output);

        // چیدمان پنجره
        setLayout(new BorderLayout(10, 10));

          add(inputPanel, BorderLayout.NORTH);
          add(scroll, BorderLayout.CENTER);
          add(buttonPanel, BorderLayout.SOUTH);

        // رویداد ثبت دانشجو
        btnAdd.addActionListener(e -> {

            String result = service.addStudent(
                    txtId.getText(),
                    txtName.getText(),
                    txtMajor.getText()
            );

            output.setText(result);
        });

        // رویداد جستجوی دانشجو
        btnSearch.addActionListener(e -> {

            String result = service.searchStudent(
                    txtId.getText()
            );

            output.setText(result);
        });

        // رویداد نمایش همه دانشجویان
        btnShow.addActionListener(e -> {

            output.setText(service.getAllStudents());
        });
    }

    // =====================================
    // SERVICE CLASS
    // =====================================

    static class StudentService {

        private ArrayList<Student> students = new ArrayList<>();

        // SERVICE METHOD 1: Add Student
        public String addStudent(String id, String name, String major) {

            if (id.trim().isEmpty() ||
                name.trim().isEmpty() ||
                major.trim().isEmpty()) {

                return "Please fill in all fields.";
            }

            for (Student s : students) {
                if (s.id.equals(id.trim())) {
                    return "This student ID already exists.";
                }
            }

            students.add(new Student(id.trim(), name.trim(), major.trim()));

            return "Student added successfully!";
        }

        // SERVICE METHOD 2: Search Student
        public String searchStudent(String id) {

            for (Student s : students) {

                if (s.id.equals(id.trim())) {

                    return "Student Found!\n\n" +
                           "ID: " + s.id + "\n" +
                           "Name: " + s.name + "\n" +
                           "Major: " + s.major;
                }
            }

            return "Student not found.";
        }

        // SERVICE METHOD 3: Get All Students
        public String getAllStudents() {

            if (students.isEmpty()) {
                return "No students registered.";
            }

            String result = "STUDENT LIST\n";
            result += "-------------------------\n";

            for (Student s : students) {
result += "ID: " + s.id + "\n";
                result += "Name: " + s.name + "\n";
                result += "Major: " + s.major + "\n";
                result += "-------------------------\n";
            }

            return result;
        }
    }

    // کلاس نگهداری اطلاعات دانشجو
    static class Student {

        String id;
        String name;
        String major;

        public Student(String id, String name, String major) {
            this.id = id;
            this.name = name;
            this.major = major;
        }
    }

    // نقطه شروع اجرای برنامه
    public static void main(String[] args) {

        SwingUtilities.invokeLater(() -> {
            new Studentservice().setVisible(true);
        });
    }
}
