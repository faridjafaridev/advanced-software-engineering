
package com.mycompany.studentservice;

import javafx.application.Application;
import javafx.collections.FXCollections;
import javafx.collections.ObservableList;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Stage;

public class StudentFX extends Application {

    private TextField txtId = new TextField();
    private TextField txtName = new TextField();
    private TextField txtMajor = new TextField();
    private TextField txtSearch = new TextField();

    private TableView<StudentData> table = new TableView<>();

    private ObservableList<StudentData> students =
            FXCollections.observableArrayList();

    @Override
    public void start(Stage stage) {

        Label title = new Label("Student Management System");
        title.setFont(Font.font("Arial", FontWeight.BOLD, 25));
        title.setTextFill(Color.WHITE);

        Label subtitle = new Label("Manage your student records");
        subtitle.setTextFill(Color.LIGHTGRAY);

        VBox header = new VBox(8, title, subtitle);
        header.setPadding(new Insets(25));
        header.setStyle("-fx-background-color: #193B60;");

        // Input Form

        Label formTitle = new Label("Student Information");
        formTitle.setFont(Font.font("Arial", FontWeight.BOLD, 18));

        txtId.setPromptText("Student ID");
        txtName.setPromptText("Full Name");
        txtMajor.setPromptText("Major");

        VBox form = new VBox(12,
                formTitle,
                txtId,
                txtName,
                txtMajor
        );

        form.setPadding(new Insets(20));
        form.setPrefWidth(260);
        form.setStyle("-fx-background-color: #F1F4F8;");

        // Buttons

        Button btnAdd = new Button("Add Student");
        Button btnUpdate = new Button("Update");
        Button btnDelete = new Button("Delete");
        Button btnClear = new Button("Clear");

        btnAdd.setMaxWidth(Double.MAX_VALUE);
        btnUpdate.setMaxWidth(Double.MAX_VALUE);
        btnDelete.setMaxWidth(Double.MAX_VALUE);
        btnClear.setMaxWidth(Double.MAX_VALUE);

        btnAdd.setStyle("-fx-background-color: #246348; -fx-text-fill: white;");
        btnUpdate.setStyle("-fx-background-color: #2878B5; -fx-text-fill: white;");
        btnDelete.setStyle("-fx-background-color: #B83B3B; -fx-text-fill: white;");
        btnClear.setStyle("-fx-background-color: #687786; -fx-text-fill: white;");

        form.getChildren().addAll(
                btnAdd, btnUpdate, btnDelete, btnClear
        );

        // Search

        txtSearch.setPromptText("Search by Student ID");

        Button btnSearch = new Button("Search");
        Button btnShowAll = new Button("Show All");

        HBox searchBox = new HBox(10,
                txtSearch, btnSearch, btnShowAll
        );

        searchBox.setAlignment(Pos.CENTER_LEFT);

        // Table

        TableColumn<StudentData, String> colId =
                new TableColumn<>("Student ID");

        colId.setCellValueFactory(
                data -> data.getValue().idProperty()
        );

        TableColumn<StudentData, String> colName =
                new TableColumn<>("Student Name");

        colName.setCellValueFactory(
                data -> data.getValue().nameProperty()
        );

        TableColumn<StudentData, String> colMajor =
                new TableColumn<>("Major");

        colMajor.setCellValueFactory(
                data -> data.getValue().majorProperty()
        );

        table.getColumns().addAll(colId, colName, colMajor);

        table.setItems(students);
        table.setColumnResizePolicy(
                TableView.CONSTRAINED_RESIZE_POLICY_FLEX_LAST_COLUMN
        );

        Label tableTitle = new Label("Student Records");
        tableTitle.setFont(Font.font("Arial", FontWeight.BOLD, 18));

        VBox center = new VBox(15,
                searchBox,
                tableTitle,
                table
        );

        center.setPadding(new Insets(25));
        VBox.setVgrow(table, Priority.ALWAYS);

        // Main Layout

        BorderPane root = new BorderPane();

        root.setTop(header);
        root.setLeft(form);
        root.setCenter(center);

        // Button Actions

        btnAdd.setOnAction(e -> addStudent());

        btnUpdate.setOnAction(e -> updateStudent());

        btnDelete.setOnAction(e -> deleteStudent());

        btnClear.setOnAction(e -> clearForm());

        btnSearch.setOnAction(e -> searchStudent());

        btnShowAll.setOnAction(e -> {
            table.setItems(students);
            txtSearch.clear();
        });

        table.getSelectionModel()
                .selectedItemProperty()
                .addListener((obs, oldValue, newValue) -> {

                    if (newValue != null) {
                        txtId.setText(newValue.getId());
                        txtName.setText(newValue.getName());
                        txtMajor.setText(newValue.getMajor());
                    }
                });

        Scene scene = new Scene(root, 1050, 650);

        stage.setTitle("Student Management System");
        stage.setMinWidth(850);
        stage.setMinHeight(550);
        stage.setScene(scene);
        stage.show();
    }

    private void addStudent() {

        String id = txtId.getText().trim();
        String name = txtName.getText().trim();
        String major = txtMajor.getText().trim();

        if (id.isEmpty() || name.isEmpty() || major.isEmpty()) {
            showMessage("Please fill in all fields.");
            return;
        }

        for (StudentData s : students) {
            if (s.getId().equals(id)) {
                showMessage("This Student ID already exists.");
                return;
            }
        }

        students.add(new StudentData(id, name, major));

        table.setItems(students);

        showMessage("Student added successfully!");

        clearForm();
    }

    private void updateStudent() {

        StudentData selected =
                table.getSelectionModel().getSelectedItem();

        if (selected == null) {
            showMessage("Please select a student from the table.");
            return;
        }

        String id = txtId.getText().trim();
        String name = txtName.getText().trim();
        String major = txtMajor.getText().trim();

        if (id.isEmpty() || name.isEmpty() || major.isEmpty()) {
            showMessage("Please fill in all fields.");
            return;
        }

        for (StudentData s : students) {
            if (s != selected && s.getId().equals(id)) {
                showMessage("This Student ID already exists.");
                return;
            }
        }

        selected.setId(id);
        selected.setName(name);
        selected.setMajor(major);

        table.refresh();

        showMessage("Student updated successfully!");
        clearForm();
    }

    private void deleteStudent() {

        StudentData selected =
                table.getSelectionModel().getSelectedItem();

        if (selected == null) {
            showMessage("Please select a student.");
            return;
        }

        students.remove(selected);

        clearForm();

        showMessage("Student deleted successfully!");
    }

    private void searchStudent() {

        String id = txtSearch.getText().trim();

        if (id.isEmpty()) {
            showMessage("Please enter a Student ID.");
            return;
        }

        ObservableList<StudentData> result =
                FXCollections.observableArrayList();

        for (StudentData s : students) {
            if (s.getId().equalsIgnoreCase(id)) {
                result.add(s);
            }
        }

        table.setItems(result);

        if (result.isEmpty()) {
            showMessage("Student not found.");
        }
    }

    private void clearForm() {

        txtId.clear();
        txtName.clear();
        txtMajor.clear();

        table.getSelectionModel().clearSelection();
    }

    private void showMessage(String message) {

        Alert alert = new Alert(Alert.AlertType.INFORMATION);

        alert.setTitle("Student Management System");
        alert.setHeaderText(null);
        alert.setContentText(message);

        alert.showAndWait();
    }

    // Temporary student model inside StudentFX

    public static class StudentData {

        private final javafx.beans.property.SimpleStringProperty id;
        private final javafx.beans.property.SimpleStringProperty name;
        private final javafx.beans.property.SimpleStringProperty major;

        public StudentData(String id, String name, String major) {
            this.id = new javafx.beans.property.SimpleStringProperty(id);
            this.name = new javafx.beans.property.SimpleStringProperty(name);
            this.major = new javafx.beans.property.SimpleStringProperty(major);
        }

        public String getId() {
            return id.get();
        }

        public String getName() {
            return name.get();
        }

        public String getMajor() {
            return major.get();
        }

        public void setId(String value) {
            id.set(value);
        }

        public void setName(String value) {
            name.set(value);
        }

        public void setMajor(String value) {
            major.set(value);
        }

        public javafx.beans.property.StringProperty idProperty() {
            return id;
        }

        public javafx.beans.property.StringProperty nameProperty() {
            return name;
        }

        public javafx.beans.property.StringProperty majorProperty() {
            return major;
        }
    }

    public static void main(String[] args) {
        launch(args);
    }
}
