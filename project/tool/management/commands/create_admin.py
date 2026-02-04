from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "管理者ユーザーを作成します（ユーザー名とパスワードを引数で指定）"

    def add_arguments(self, parser):
        parser.add_argument("username", type=str, help="ユーザー名")
        parser.add_argument("password", type=str, help="パスワード")
        parser.add_argument(
            "--email",
            type=str,
            default="",
            help="メールアドレス（省略可）",
        )
        parser.add_argument(
            "--update",
            action="store_true",
            help="既存ユーザーが存在する場合、パスワードを上書き更新する",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"]
        password = options["password"]
        email = options["email"]
        update = options["update"]

        if User.objects.filter(username=username).exists():
            if update:
                user = User.objects.get(username=username)
                user.set_password(password)
                if email:
                    user.email = email
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"管理者ユーザー '{username}' のパスワードを更新しました"
                    )
                )
                return
            else:
                raise CommandError(f"ユーザー '{username}' は既に存在します")

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
        )

        self.stdout.write(
            self.style.SUCCESS(f"管理者ユーザー '{username}' を作成しました")
        )
