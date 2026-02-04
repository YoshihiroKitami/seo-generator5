from django import forms

from .models import Article


class KeywordForm(forms.Form):
    """キーワード入力フォーム"""

    keyword = forms.CharField(
        label="キーワード",
        max_length=255,
        widget=forms.TextInput(
            attrs={
                "class": "input input-bordered w-full",
                "placeholder": "例: Python プログラミング 入門",
                "autofocus": True,
            }
        ),
    )


class OutlineForm(forms.ModelForm):
    """構成案編集フォーム"""

    class Meta:
        model = Article
        fields = ["title", "meta_description"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "input input-bordered w-full",
                    "placeholder": "記事タイトル",
                }
            ),
            "meta_description": forms.Textarea(
                attrs={
                    "class": "textarea textarea-bordered w-full",
                    "placeholder": "メタディスクリプション（120-160文字）",
                    "rows": 3,
                }
            ),
        }


class ContentForm(forms.ModelForm):
    """本文編集フォーム"""

    class Meta:
        model = Article
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "textarea textarea-bordered w-full font-mono",
                    "rows": 20,
                    "placeholder": "Markdown形式で本文を入力...",
                }
            ),
        }
