using System.Text;
using System.Xml.Linq;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

var inventory = new InventoryService();
var pricing = new PricingService();
var orderService = new OrderService(inventory, pricing);

const string ns = "http://example.org/order-service";

app.MapGet("/OrderService.svc", (HttpContext ctx) =>
{
    if (!ctx.Request.Query.ContainsKey("wsdl"))
        return Results.Text("برای دریافت سند WSDL از ?wsdl استفاده کنید.", "text/plain; charset=utf-8");

    var baseUrl = $"{ctx.Request.Scheme}://{ctx.Request.Host}{ctx.Request.Path}";
    string wsdl = $"""
        <?xml version="1.0" encoding="utf-8"?>
        <definitions xmlns="http://schemas.xmlsoap.org/wsdl/"
                     xmlns:tns="{ns}"
                     xmlns:soap="http://schemas.xmlsoap.org/wsdl/soap/"
                     xmlns:xsd="http://www.w3.org/2001/XMLSchema"
                     targetNamespace="{ns}">
          <types>
            <xsd:schema targetNamespace="{ns}">
              <xsd:element name="PlaceOrderRequest">
                <xsd:complexType>
                  <xsd:sequence>
                    <xsd:element name="ProductId" type="xsd:int"/>
                    <xsd:element name="Quantity" type="xsd:int"/>
                  </xsd:sequence>
                </xsd:complexType>
              </xsd:element>
              <xsd:element name="PlaceOrderResponse">
                <xsd:complexType>
                  <xsd:sequence>
                    <xsd:element name="IsSuccess" type="xsd:boolean"/>
                    <xsd:element name="Message" type="xsd:string"/>
                    <xsd:element name="FinalPrice" type="xsd:decimal"/>
                  </xsd:sequence>
                </xsd:complexType>
              </xsd:element>
            </xsd:schema>
          </types>
          <message name="PlaceOrderInput">
            <part name="parameters" element="tns:PlaceOrderRequest"/>
          </message>
          <message name="PlaceOrderOutput">
            <part name="parameters" element="tns:PlaceOrderResponse"/>
          </message>
          <portType name="OrderServicePortType">
            <operation name="PlaceOrder">
              <input message="tns:PlaceOrderInput"/>
              <output message="tns:PlaceOrderOutput"/>
            </operation>
          </portType>
          <binding name="OrderServiceBinding" type="tns:OrderServicePortType">
            <soap:binding transport="http://schemas.xmlsoap.org/soap/http"/>
            <operation name="PlaceOrder">
              <soap:operation soapAction="{ns}/PlaceOrder"/>
              <input><soap:body use="literal"/></input>
              <output><soap:body use="literal"/></output>
            </operation>
          </binding>
          <service name="OrderService">
            <port name="OrderServicePort" binding="tns:OrderServiceBinding">
              <soap:address location="{baseUrl}"/>
            </port>
          </service>
        </definitions>
        """;

    return Results.Content(wsdl, "text/xml; charset=utf-8");
});

app.MapPost("/OrderService.svc", async (HttpContext ctx) =>
{
    using var reader = new StreamReader(ctx.Request.Body, Encoding.UTF8);
    string xml = await reader.ReadToEndAsync();

    var doc = XDocument.Parse(xml);
    XNamespace tns = ns;

    int productId = int.Parse(doc.Descendants(tns + "ProductId").FirstOrDefault()?.Value ?? "0");
    int quantity = int.Parse(doc.Descendants(tns + "Quantity").FirstOrDefault()?.Value ?? "0");

    var result = orderService.PlaceOrder(productId, quantity);

    string soapResponse = $"""
        <?xml version="1.0" encoding="utf-8"?>
        <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
          <soap:Body>
            <PlaceOrderResponse xmlns="{ns}">
              <IsSuccess>{result.IsSuccess.ToString().ToLower()}</IsSuccess>
              <Message>{System.Security.SecurityElement.Escape(result.Message)}</Message>
              <FinalPrice>{result.FinalPrice}</FinalPrice>
            </PlaceOrderResponse>
          </soap:Body>
        </soap:Envelope>
        """;

    return Results.Content(soapResponse, "text/xml; charset=utf-8");
});

app.Run();

record Product(int Id, string Name, decimal UnitPrice, int Stock);

class InventoryService
{
    private readonly Dictionary<int, Product> _items = new()
    {
        [1] = new(1, "لپ‌تاپ", 35_000_000m, 5),
        [2] = new(2, "ماوس", 850_000m, 15)
    };

    public Product? Get(int id) => _items.TryGetValue(id, out var p) ? p : null;

    public bool HasStock(int id, int qty) => Get(id) is { } p && p.Stock >= qty;

    public void Reduce(int id, int qty)
    {
        if (_items.TryGetValue(id, out var p))
            _items[id] = p with { Stock = p.Stock - qty };
    }
}

class PricingService
{
    public decimal CalcFinal(decimal unitPrice, int qty)
    {
        var total = unitPrice * qty;
        return qty >= 3 ? total * 0.90m : total;
    }
}

class OrderService(InventoryService inventory, PricingService pricing)
{
    public (bool IsSuccess, string Message, decimal FinalPrice) PlaceOrder(int productId, int quantity)
    {
        var product = inventory.Get(productId);
        if (product is null) return (false, "کالا یافت نشد.", 0);
        if (quantity <= 0 || !inventory.HasStock(productId, quantity))
            return (false, "موجودی کافی نیست.", 0);

        var finalPrice = pricing.CalcFinal(product.UnitPrice, quantity);
        inventory.Reduce(productId, quantity);
        return (true, $"ثبت شد: {product.Name} x{quantity}", finalPrice);
    }
}