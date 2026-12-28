using CoreWCF;
using CoreWCF.Configuration;
using CoreWCF.Description;
using SimpleSoapService.Contracts;
using SimpleSoapService.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddServiceModelServices();
builder.Services.AddServiceModelMetadata();

var app = builder.Build();

var metadataBehavior = app.Services
    .GetRequiredService<ServiceMetadataBehavior>();

metadataBehavior.HttpGetEnabled = true;

app.UseServiceModel(serviceBuilder =>
{
    serviceBuilder.AddService<CalculatorService>();

    serviceBuilder.AddServiceEndpoint<CalculatorService, ICalculatorService>(
        new BasicHttpBinding(),
        "/CalculatorService"
    );
});

app.Run();
