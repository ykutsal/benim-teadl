import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api.dart';

class User {
  final String id;
  final String username;
  String? avatar;
  String? avatarUrl;
  bool? emailVerified;

  User(this.id, this.username, {this.avatar, this.avatarUrl}) {}

  static User loadJSON(Map<String,dynamic> input) {
    User newUser = User(input['_id'], input['username'], avatar: input['avatar'], avatarUrl: input['avatarUrl']);
    newUser.emailVerified = input['emailVerified'];
    return newUser;
  }
}

class AppModel extends ChangeNotifier {
  User? user;
  void setUser(User? u) {
    user = u;
    notifyListeners();
  }

  void verifyEmail() {
    if (user != null) {
      user!.emailVerified = true;
      notifyListeners();
    }
  }

  String? apiToken;
  Future<void> setToken(String? newToken) async {
    apiToken = newToken;
    SharedPreferences prefs = await SharedPreferences.getInstance();      
    if (apiToken != null) {
      Api api = Api(token: apiToken!);       
      prefs.setString('apiToken', apiToken!);
      var data = await api.request('GET', '/users/me');
      if (data['success'] == true) {
        setUser(User.loadJSON(data['payload']));
        print(data);
      }
    } else {
      prefs.remove('apiToken');
    }
  }
}
