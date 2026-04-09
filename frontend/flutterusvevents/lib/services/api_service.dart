import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/event_model.dart';

class ApiService {
  final String baseUrl = "http://localhost:8000/api";

  Future<String?> _getToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString('jwt_token');
  }

  // Obține evenimentele filtrate
  Future<List<EventModel>> fetchEvents({int? categorieId}) async {
    String url = "$baseUrl/events/";
    if (categorieId != null) url += "?categorie=$categorieId";

    final response = await http.get(Uri.parse(url));
    if (response.statusCode == 200) {
      List data = jsonDecode(response.body);
      return data.map((e) => EventModel.fromJson(e)).toList();
    }
    throw Exception("Eroare la încărcarea evenimentelor");
  }

  // Înscriere la eveniment
  Future<bool> registerForEvent(int eventId) async {
    final token = await _getToken();
    final response = await http.post(
      Uri.parse("$baseUrl/events/register"),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
      body: jsonEncode({'eveniment_id': eventId}),
    );
    return response.statusCode == 200;
  }

  // Trimitere Feedback (cu AI sentiment score în spate)
  Future<bool> submitFeedback(int eventId, int rating, String comentariu) async {
    final token = await _getToken();
    final response = await http.post(
      Uri.parse("$baseUrl/feedback/"),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
      body: jsonEncode({
        'eveniment_id': eventId,
        'rating': rating,
        'comentariu': comentariu,
      }),
    );
    return response.statusCode == 200;
  }
}