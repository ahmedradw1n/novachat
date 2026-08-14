import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:uuid/uuid.dart';

class ApiService {
  static const String baseUrl = "[YOUR_BACKEND_URL]";

  static String? sessionId;

  static Future<void> initSession() async {
    sessionId ??= const Uuid().v4();
  }

  static Stream<String> sendMessageStream(String message) async* {
    await initSession();

    final request = http.Request(
      'POST',
      Uri.parse("$baseUrl/chat"),
    );

    request.headers['Content-Type'] = 'application/json';

    request.body = jsonEncode({
      "message": message,
      "session_id": sessionId,
    });

    final response = await request.send();

    String buffer = "";

    await for (final chunk in response.stream.transform(utf8.decoder)) {
      buffer += chunk;

      final lines = buffer.split('\n');

      buffer = lines.removeLast();

      for (final line in lines) {
        if (line.trim().isEmpty) continue;

        try {
          final jsonData = jsonDecode(line);

          if (jsonData["type"] == "token") {
            yield jsonData["content"];
          }

          if (jsonData["type"] == "done") {
            sessionId = jsonData["session_id"];
          }
        } catch (_) {}
      }
    }
  }
}
