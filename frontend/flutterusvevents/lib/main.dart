import 'dart:convert';
import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutterusvevents/screens/event_list_screen.dart';
import 'package:google_sign_in_web/web_only.dart' as web show renderButton;
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import 'package:google_sign_in/google_sign_in.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  
  // INITIALIZARE UNICĂ - Rezolvă problemele de relogare pe Web
  await GoogleSignIn.instance.initialize();
  
  runApp(const UsvApp());
}

class UsvApp extends StatelessWidget {
  const UsvApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
    debugShowCheckedModeBanner: false,
    theme: ThemeData(useMaterial3: true, colorSchemeSeed: Colors.blue),
    home: const AuthCheck(),
  );
}

class AuthCheck extends StatefulWidget {
  const AuthCheck({super.key});
  @override
  State<AuthCheck> createState() => _AuthCheckState();
}

class _AuthCheckState extends State<AuthCheck> {
  @override
  void initState() { super.initState(); _check(); }
  
  _check() async {
    final p = await SharedPreferences.getInstance();
    final token = p.getString('jwt_token');
    if (!mounted) return;
    
    if (token != null) {
      Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const HomeScreen()));
    } else {
      Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const LoginScreen()));
    }
  }
  @override
  Widget build(BuildContext context) => const Scaffold(body: Center(child: CircularProgressIndicator()));
}

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _email = TextEditingController(), _pass = TextEditingController();
  bool _loading = false; 
  String _err = '';
  StreamSubscription? _sub;

  @override
  void initState() {
    super.initState();
    // Ascultăm evenimentele Google (Singleton-ul este deja inițializat în main)
    _sub = GoogleSignIn.instance.authenticationEvents.listen((e) async {
      if (e is GoogleSignInAuthenticationEventSignIn) {
        final auth = await e.user.authentication;
        if (mounted) _handleGoogle(auth.idToken);
      }
    });
  }

  @override
  void dispose() { 
    _sub?.cancel(); 
    _email.dispose(); 
    _pass.dispose(); 
    super.dispose(); 
  }

  _handleGoogle(String? token) async {
    if (token == null || !mounted) return;
    setState(() => _loading = true);
    try {
      final r = await http.post(Uri.parse('http://localhost:8000/api/auth/google'),
          headers: {'Content-Type': 'application/json'}, body: jsonEncode({'credential': token}));
      
      if (r.statusCode == 200) {
        final p = await SharedPreferences.getInstance();
        await p.setString('jwt_token', jsonDecode(r.body)['access_token']);
        if (mounted) Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const HomeScreen()));
      } else {
        if (mounted) setState(() => _err = 'Doar @student.usv.ro permis');
      }
    } catch (e) { if (mounted) setState(() => _err = 'Eroare server'); }
    finally { if (mounted) setState(() => _loading = false); }
  }

  _login() async {
    if (_email.text.isEmpty || _pass.text.isEmpty) return;
    setState(() { _loading = true; _err = ''; });
    try {
      final r = await http.post(Uri.parse('http://localhost:8000/api/auth/login'), 
          body: {'username': _email.text.trim(), 'password': _pass.text.trim()});
      
      if (r.statusCode == 200) {
        final p = await SharedPreferences.getInstance();
        await p.setString('jwt_token', jsonDecode(r.body)['access_token']);
        if (mounted) Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const HomeScreen()));
      } else { 
        if (mounted) setState(() => _err = 'Date invalide'); 
      }
    } catch (e) { if (mounted) setState(() => _err = 'Eroare rețea'); }
    finally { if (mounted) setState(() => _loading = false); }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: Center(
      child: Container(
        padding: const EdgeInsets.all(20),
        width: 350, 
        child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
          const Text('USV Events', style: TextStyle(fontSize: 32, fontWeight: FontWeight.bold, color: Colors.blue)),
          const SizedBox(height: 30),
          TextField(controller: _email, decoration: const InputDecoration(labelText: 'Email', border: OutlineInputBorder())),
          const SizedBox(height: 15),
          TextField(controller: _pass, obscureText: true, decoration: const InputDecoration(labelText: 'Parolă', border: OutlineInputBorder())),
          if (_err.isNotEmpty) Padding(padding: const EdgeInsets.all(8.0), child: Text(_err, style: const TextStyle(color: Colors.red))),
          const SizedBox(height: 20),
          _loading ? const CircularProgressIndicator() : Column(children: [
            SizedBox(width: double.infinity, height: 45, child: ElevatedButton(onPressed: _login, child: const Text('Login Organizator'))),
            const SizedBox(height: 25),
            const Row(children: [Expanded(child: Divider()), Padding(padding: EdgeInsets.symmetric(horizontal: 10), child: Text("SAU")), Expanded(child: Divider())]),
            const SizedBox(height: 25),
            // Butonul Google
            web.renderButton(),
          ])
        ]),
      ),
    ),
  );
}

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});
  
  Future<void> _logout(BuildContext context) async {
    // 1. Ștergem token-ul local
    final p = await SharedPreferences.getInstance();
    await p.remove('jwt_token');

    // 2. DISCONNECT - Foarte important pentru a putea alege alt cont Google la relogare
    try {
      await GoogleSignIn.instance.disconnect();
    } catch (e) {
      await GoogleSignIn.instance.signOut();
    }

    // 3. Navigăm înapoi la Login
    if (context.mounted) {
      Navigator.of(context).pushAndRemoveUntil(
        MaterialPageRoute(builder: (context) => const LoginScreen()),
        (route) => false,
      );
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(
      title: const Text('Dashboard USV'), 
      actions: [IconButton(icon: const Icon(Icons.logout), onPressed: () => _logout(context))]
    ),
    body: EventListScreen(),
  );
}