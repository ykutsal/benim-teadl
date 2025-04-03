import 'package:flutter/material.dart';
import 'package:flutter/cupertino.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import 'package:fluttertoast/fluttertoast.dart';
import 'api.dart';
import 'model.dart';
import 'lib.dart';

class _VerifyEmailScreenState extends State<VerifyEmailScreen> {
  final String? token;
  bool loading = false;
  String? error;
  String? success;
  Api api = Api();
  _VerifyEmailScreenState({required this.token});

  @override
  initState() {
    super.initState();
    _verify(context);
  }
 
  void _verify(BuildContext context) async {
    if (token == null) {
      return;
    }
    setState(() {
      loading = true;
      error = null;
      success = null;
    });
    AppModel model = Provider.of<AppModel>(context, listen: false);
    var data = await api.request('PUT', '/accounts/email/verified', {'token': token});
    if (data['success'] == true) {
      model.verifyEmail();
      setState(() {
        loading = false;
        success = 'Email verified successfully';
      });
      Fluttertoast.showToast(
        msg: "Email verified successfully",
        toastLength: Toast.LENGTH_LONG,
        gravity: ToastGravity.CENTER,
        timeInSecForIosWeb: 10,
        backgroundColor: Colors.green[800],
        textColor: Colors.white,
        fontSize: 20.0
      );
      context.go('/');
    } else {
      setState(() {
        loading = false;
        error = data['message'];
      });
    }
  }

  void _resend(BuildContext context) async {
    setState(() {
      loading = true;
      error = null;
      success = null;
    });
    var data = await api.request('POST', '/accounts/email/verificationRequests', null);
    if (data['success'] == true) {
      setState(() {
        success = 'Verification email sent. Remember to check your spam folder.';
      }); 
    } else {
      setState(() {
        error = data['message'];
        loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    AppModel model = Provider.of<AppModel>(context);
    User? user = model.user;
    return Scaffold(
      appBar: AppBar(
        title: Text('Email Verification'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(8),
        children: <Widget>[
          Text('Please verify your email address', style: Theme.of(context).textTheme.titleLarge),
          SizedBox(height: 20),
          if (loading) Container(
            alignment: Alignment.center,
            child: CircularProgressIndicator(),
          ),
          SizedBox(height: 20),
          Text('We have sent you an email with a verification link. Please tap the link in the email to verify your email address.', style: Theme.of(context).textTheme.bodyMedium),
          SizedBox(height: 20),
          if (user != null && user.email != null)
            Row(
              children: [
                Expanded(
                 child: TextField(
                    enabled: false,
                    controller: TextEditingController()..text = user.email!,
                    decoration: InputDecoration(
                      labelText: 'Email address to verify',
                      hintText: user.email,
                      border: OutlineInputBorder(),
                    ),
                  ),
                ),
                TextButton(
                  onPressed: () => context.push('/account'),
                  child: Text('Edit Email'),
                ),
              ]
            ),
          SizedBox(height: 20),
          if (success != null) Alert(
            title: 'Success',
            description: success!,
            type: 'success',
          ),
          if (error != null) Alert(
            title: 'There was a problem',
            description: error!,
            type: 'failure',
          ),
          SizedBox(height: 20),
          ElevatedButton(
            onPressed: () => _resend(context),
            child: Text('Resend Verification Email'),
          ), 
          SizedBox(height: 20),
          TextButton(
            onPressed: () => context.go('/'),
            child: Text('Cancel'),
          ),
        ]
      ),
    );
  }
}

class VerifyEmailScreen extends StatefulWidget {
  final String? token;
  @override
  VerifyEmailScreen({required this.token});
  _VerifyEmailScreenState createState() => _VerifyEmailScreenState(token: token);
}
