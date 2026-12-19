using System.Globalization;
using System.Text.Json;
using System.Text.Json.Serialization;
using Eden.Server.Domain;

namespace Eden.Server.Api.Infrastructure;

/// <summary>Writes every time with the Bangkok offset (2026-12-18T16:30:00+07:00). Reads a time with any offset.</summary>
public sealed class BangkokDateTimeOffsetConverter : JsonConverter<DateTimeOffset>
{
    public override DateTimeOffset Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options) =>
        DateTimeOffset.Parse(reader.GetString() ?? throw new JsonException("A time was expected."), CultureInfo.InvariantCulture, DateTimeStyles.RoundtripKind);

    public override void Write(Utf8JsonWriter writer, DateTimeOffset value, JsonSerializerOptions options) =>
        writer.WriteStringValue(BangkokTime.ToBangkok(value).ToString("yyyy-MM-dd'T'HH:mm:ss.FFFFFFFzzz", CultureInfo.InvariantCulture));
}
