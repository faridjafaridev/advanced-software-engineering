
<?php

header("Content-Type: application/json; charset=UTF-8");

// ارسال پاسخ JSON با کد وضعیت HTTP
function sendResponse($data, $statusCode = 200)
{
    http_response_code($statusCode);

    echo json_encode(
        $data,
        JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE
    );

    exit;
}

// اطلاعات سرویس
$serviceName = "وب‌سرویس حسابگر مهرداد";

// دریافت نوع عملیات
$action = $_GET["action"] ?? "";

// دریافت دو عدد
$a = $_GET["a"] ?? null;
$b = $_GET["b"] ?? null;

// بررسی عملیات
if ($action === "") {
    sendResponse([
        "service" => "وب‌سرویس حسابگر مهرداد",
        "message" => "به وب‌سرویس حسابگر مهرداد خوش آمدید",
        "status" => "success",
        "available_operations" => [
            "add",
            "subtract",
            "multiply",
            "divide"
        ],
        "example" => "?action=add&a=10&b=20"
    ]);
}

// بررسی معتبر بودن ورودی‌ها
if (!is_numeric($a) || !is_numeric($b)) {
    sendResponse([
        "status" => "error",
        "message" => "Please enter two valid numbers."
    ], 400);
}

$a = (float) $a;
$b = (float) $b;

// اجرای عملیات
switch ($action) {

    case "add":
        $operation = "جمع";
        $result = $a + $b;
        break;

    case "subtract":
        $operation = "تفریق";
        $result = $a - $b;
        break;

    case "multiply":
        $operation = "ضرب";
        $result = $a * $b;
        break;

    case "divide":

        if ($b == 0) {
            sendResponse([
                "status" => "error",
                "message" => "Division by zero is not allowed."
            ], 400);
        }

        $operation = "تقسیم";
        $result = $a / $b;
        break;

    default:
        sendResponse([
            "status" => "error",
            "message" => "Unknown operation."
        ], 404);
}

// ساخت پاسخ سرویس
sendResponse([
    "service" => $serviceName,
    "operation" => $operation,
    "input" => [
        "a" => $a,
        "b" => $b
    ],
    "result" => $result,
    "status" => "success"
]);

?>
