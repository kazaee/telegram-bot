import routeros_api
from app.config import MIKROTIK_HOST, MIKROTIK_USER, MIKROTIK_PASSWORD

class MikrotikClient:
    def __init__(self):
        self.connection = None
        self.connect()

    def connect(self):
        try:
            self.connection = routeros_api.RouterOsApiPool(
                host=MIKROTIK_HOST,
                username=MIKROTIK_USER,
                password=MIKROTIK_PASSWORD,
                plaintext_login=True,  # برای تست، بعداً با SSL تغییر بده
                port=8728  # پورت پیش‌فرض API Mikrotik
            )
            print("✅ Connected to Mikrotik successfully.")
        except Exception as e:
            print(f"❌ Error connecting to Mikrotik: {e}")
            raise

    def disconnect(self):
        if self.connection:
            self.connection.disconnect()
            print("🔌 Disconnected from Mikrotik.")

    def create_user(self, username, password, group='default'):
        """
        ایجاد یوزر جدید در Mikrotik User Manager
        group: پیش‌فرض 'default'
        """
        api = self.connection.get_api()
        try:
            api.get_resource('/user-manager/user').add(
                name=str(username),
                password=str(password),
                group=str(group)
            )
            print(f"✅ User {username} created successfully.")
            return True
        except Exception as e:
            print(f"❌ Error creating user {username}: {e}")
            return False

    def assign_profile(self, username, profile):
        """
        اساین پلن (profile) به یوزر
        profile: نام پلن مثل "30 day 30 G"
        """
        api = self.connection.get_api()
        try:
            # ابتدا چک کن یوزر وجود داره
            users = api.get_resource('/user-manager/user').get(name=str(username))
            if not users:
                print(f"⚠️ User {username} not found, cannot assign profile.")
                return False
            api.get_resource('/user-manager/user-profile').add(
                user=str(username),
                profile=str(profile)
            )
            print(f"✅ Profile {profile} assigned to user {username} successfully.")
            return True
        except Exception as e:
            print(f"❌ Error assigning profile to {username}: {e}")
            return False

    def get_user_stats(self, username):
        """
        گرفتن آمار یوزر (مثل حجم مصرف‌شده)
        """
        api = self.connection.get_api()
        try:
            user = api.get_resource('/user-manager/user').get(name=str(username))
            if user:
                stats = {
                    'uptime': user[0].get('uptime', '0s'),
                    'download': int(user[0].get('download-used', 0)),
                    'upload': int(user[0].get('upload-used', 0))
                }
                print(f"✅ Stats for {username}: {stats}")
                return stats
            else:
                print(f"⚠️ User {username} not found.")
                return None
        except Exception as e:
            print(f"❌ Error getting stats for {username}: {e}")
            return None

    def delete_user(self, username):
        """
        حذف یوزر از Mikrotik User Manager
        """
        api = self.connection.get_api()
        try:
            user = api.get_resource('/user-manager/user').get(name=str(username))
            if user:
                user_id = user[0].get('.id')  # استخراج .id
                if not user_id:
                    print(f"⚠️ No .id found for user {username}, cannot delete.")
                    return False
                api.get_resource('/user-manager/user').remove('.id=' + user_id)
                print(f"✅ User {username} deleted successfully.")
                return True
            else:
                print(f"⚠️ User {username} not found.")
                return False
        except Exception as e:
            print(f"❌ Error deleting user {username}: {e}")
            return False

# برای تست
if __name__ == "__main__":
    client = MikrotikClient()
    try:
        # تست ایجاد یوزر
        client.create_user("testuser1", "testpass123")
        # تست اساین پلن
        client.assign_profile("testuser1", "30 day 30 G")
        # تست گرفتن آمار
        stats = client.get_user_stats("testuser1")
        # تست حذف یوزر
        client.delete_user("testuser1")
    finally:
        client.disconnect()
