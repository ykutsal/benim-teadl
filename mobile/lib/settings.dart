import 'package:flutter/material.dart';
import 'package:flutter/cupertino.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:provider/provider.dart';
import 'package:go_router/go_router.dart';
import 'api.dart';
import 'model.dart';

class SettingsScreen extends StatelessWidget {
  final TextEditingController _passwordController = TextEditingController();

  SettingsScreen({super.key});
 
  void _logout(BuildContext context) async {
    AppModel model = Provider.of<AppModel>(context, listen: false);
    Api api = Api();
    api.request('POST', '/accounts/logout');
    model.setToken(null);
    model.setUser(null);
    context.pop();
  }

  void _deleteAccount(BuildContext context) async {

    AlertDialog alert = AlertDialog(
      title: Text('Delete your Treadl account'),
      content: Column(children: [
        Text('We will remove your account, along with any projects and items you\'ve created. To continue, please enter your account password.'),
        SizedBox(height: 20),
        TextField(
          controller: _passwordController,
          obscureText: true,
          decoration: InputDecoration(
            hintText: 'Type your password...', labelText: 'Account Password'
          )
        ),
      ]),
      actions: [
        TextButton(
          child: Text('Cancel'),
          onPressed: () => context.pop(),
        ),
        ElevatedButton(
          child: Text('Delete Account'),
          onPressed: () async {
            Api api = Api();
            var data = await api.request('DELETE', '/accounts', {'password': _passwordController.text});
            if (data['success'] == true) {
              if (!context.mounted) return;
              AppModel model = Provider.of<AppModel>(context, listen: false);
              model.setToken(null);
              model.setUser(null);
              context.go('/home');
            } else {
              if (!context.mounted) return;
              showDialog(
                context: context,
                builder: (BuildContext context) => CupertinoAlertDialog(
                  title: Text('There was a problem with deleting your account'),
                  content: Text(data['message']),
                  actions: <Widget>[
                    CupertinoDialogAction(
                      isDefaultAction: true,
                      child: Text('OK'),
                      onPressed: () => context.pop(),
                    ),
                  ],
                )
              );
            }
          }
        ),
      ],
    );

    showDialog(
      context: context,
      builder: (BuildContext context) {
        return alert;
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    AppModel model = Provider.of<AppModel>(context);
    User? user = model.user;
    return Scaffold(
      appBar: AppBar(
        title: Text('About Treadl'),
      ),
      body:ListView(
        padding: const EdgeInsets.all(10),
        children: <Widget>[
          Container(
            margin: const EdgeInsets.only(top: 10.0, bottom: 10.0),
            child: 
              Text('Thanks for using Treadl', style: Theme.of(context).textTheme.titleLarge),
          ),
          Text("Treadl is an app for managing your projects and for keeping in touch with your weaving communities.\n\nWe're always trying to make Treadl better, so if you have any feedback please let us know!", style: Theme.of(context).textTheme.bodyMedium),

          SizedBox(height: 30),

          user != null ? Column(
            children: [
              ListTile(
                leading: Icon(Icons.exit_to_app),
                title: Text('Logout'),
                onTap: () => _logout(context),
              ),
              ListTile(
                leading: Icon(Icons.mode_edit),
                title: Text('Edit Account'),
                onTap: () => context.push('/account'),
              ),
              ListTile(
                leading: Icon(Icons.delete),
                title: Text('Delete Account'),
                onTap: () => _deleteAccount(context),
              ),
            ]
          ) : ElevatedButton(
            child: Text('Join Treadl'),
            onPressed: () => context.push('/welcome'),
          ),

          SizedBox(height: 30),

          ListTile(
            leading: Icon(Icons.email),
            title: Text('Email Us'),
            onTap: () {
              Uri emailLaunchUri = Uri(
               scheme: 'mailto',
               path: 'hello@treadl.com',
               queryParameters: {
                'subject': 'Mobile App Contact',
                'body': ''
               },
              );
              launchUrl(Uri.parse(emailLaunchUri.toString()));
            }
          ),
          ListTile(
            leading: Icon(Icons.link),
            trailing: Icon(Icons.explore),
            title: Text('Visit Our Website'),
            onTap: () => launchUrl(Uri.parse('https://treadl.com')),
          ),
          ListTile(
            leading: Icon(Icons.insert_drive_file),
            trailing: Icon(Icons.explore),
            title: Text('Terms of Use'),
            onTap: () => launchUrl(Uri.parse('https://treadl.com/terms-of-use')),
          ),
          ListTile(
            leading: Icon(Icons.insert_drive_file),
            trailing: Icon(Icons.explore),
            title: Text('Privacy Policy'),
            onTap: () => launchUrl(Uri.parse('https://treadl.com/privacy')),
          ),
        ]
      ),
    );
  }
}
