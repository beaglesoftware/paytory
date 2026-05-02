from django.contrib.auth.models import Group, User
from rest_framework import serializers

class UserSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = User
        fields = ["url", "username", "email", "groups"]

class GroupSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Group
        fields = ["url", "name"]

class SignUpSerializer(serializers.ModelSerializer):
    class Meta:
        model = User  # Use the built-in Django User model for this example
        fields = ("username", "email", "password")
        # Note: We explicitly exclude 'password' from being read back, but we will handle it separately below.

    def create(self, validated_data):
        """
        Custom save method to handle password hashing securely before saving.
        """
        # Extract data from the validated dictionary
        username = validated_data.get("username")
        email = validated_data.get("email")
        password = validated_data.get("password")

        # Create the user object using Django's built-in create method
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,  # Django handles hashing automatically here!
        )
        return user
