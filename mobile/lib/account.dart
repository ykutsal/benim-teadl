import 'package:flutter/material.dart';
import 'package:flutter/cupertino.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import 'package:fluttertoast/fluttertoast.dart';
import 'api.dart';
import 'model.dart';
import 'lib.dart';

class _AccountScreenState extends State<AccountScreen> {
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _usernameController = TextEditingController();
  bool loading = false;
  Api api = Api();

  @override
  initState() {
    super.initState();
    AppModel model = Provider.of<AppModel>(context, listen: false);
    if (model.user != null) {
      _emailController.text = model.user!.email! ?? '';
      _usernameController.text = model.user!.username! ?? '';
    }
  }

  void _saveEmail(BuildContext context) async {
    setState(() {
      loading = true;
    });
    AppModel model = Provider.of<AppModel>(context, listen: false);
    var data = await api.request('PUT', '/accounts/email', {'email': _emailController.text});
    if (data['success'] == true) {
      model.setUserEmail(_emailController.text);
      setState(() {
        loading = false;
      });
      Fluttertoast.showToast(
        msg: "Email updated successfully",
        toastLength: Toast.LENGTH_LONG,
        gravity: ToastGravity.BOTTOM,
        timeInSecForIosWeb: 10,
        backgroundColor: Colors.green[800],
        textColor: Colors.white,
      );
    } else {
      setState(() {
        loading = false;
      });
      Fluttertoast.showToast(
        msg: data['message'],
        toastLength: Toast.LENGTH_LONG,
        gravity: ToastGravity.BOTTOM,
        timeInSecForIosWeb: 10,
        backgroundColor: Colors.red[800],
        textColor: Colors.white,
      );
    }
  }

  void _saveUsername(BuildContext context) async {
    setState(() {
      loading = true;
    });
    AppModel model = Provider.of<AppModel>(context, listen: false);
    var data = await api.request('PUT', '/users/${model.user?.username}', {'username': _usernameController.text});
    if (data['success'] == true) {
      model.setUserUsername(_usernameController.text);
      setState(() {
        loading = false;
      });
      Fluttertoast.showToast(
        msg: "Username updated successfully",
        toastLength: Toast.LENGTH_LONG,
        gravity: ToastGravity.BOTTOM,
        timeInSecForIosWeb: 10,
        backgroundColor: Colors.green[800],
        textColor: Colors.white,
      );
    } else {
      setState(() {
        loading = false;
      });
      Fluttertoast.showToast(
        msg: data['message'],
        toastLength: Toast.LENGTH_LONG,
        gravity: ToastGravity.BOTTOM,
        timeInSecForIosWeb: 10,
        backgroundColor: Colors.red[800],
        textColor: Colors.white,
      );
    }
  }
  

  @override
  Widget build(BuildContext context) {
    AppModel model = Provider.of<AppModel>(context);
    User? user = model.user;
    return Scaffold(
      appBar: AppBar(
        title: Text('Edit Account'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(8),
        children: <Widget>[
          Text('Account email address', style: Theme.of(context).textTheme.titleLarge),
          SizedBox(height: 10),
          Row(
            children: [
              Expanded(child: TextField(
                controller: _emailController,
                decoration: InputDecoration(
                  hintText: 'sam@example.com', labelText: 'Account email address',
                  border: OutlineInputBorder(),
                ),
              )),
              TextButton(
                child: Text('Save'),
                onPressed: () => _saveEmail(context),
              ),
            ],
          ),

          SizedBox(height: 20),
          Text('Account username', style: Theme.of(context).textTheme.titleLarge),
          SizedBox(height: 10),
          Row(
            children: [
              Expanded(child: TextField(
                controller: _usernameController,
                decoration: InputDecoration(
                  hintText: 'sam', labelText: 'Account username',
                  border: OutlineInputBorder(),
                ),
              )),
              TextButton(
                child: Text('Save'),
                onPressed: () {
                  _saveUsername(context);
                },
              ),
            ],
          ),

          SizedBox(height: 20),
          Text('To edit your profile or change your password, please use the Treadl website.', style: Theme.of(context).textTheme.bodyMedium),
          SizedBox(height: 20),
          ElevatedButton(
            child: Text('Open Treadl website'),
            onPressed: () {
              launch('https://treadl.com/${model.user?.username}');
            },
          ),
        ]
      ),
    );
  }
}

class AccountScreen extends StatefulWidget {
  @override
  AccountScreen();
  _AccountScreenState createState() => _AccountScreenState();
}
