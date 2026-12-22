import 'package:http/http.dart' as http;
class CatalogueClient {
  final String hote = 'http://localhost:8000';
  Future<void> livres() async { await http.get(Uri.parse('$hote/api/livres/')); }
}
