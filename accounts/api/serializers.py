from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import RoleChoices, User, GenderChoices, BloodGroupChoices, MedicalHistory


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "phone_number",
            "date_of_birth",
            "blood_group",
            "city",
        ]

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(write_only=True)
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError("User doesn't exist")
        
        if user and not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials")

        attrs["user"] = user
        return attrs

    def to_representation(self, instance):
        user = self.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        role = getattr(user, "role", None)

        return {
            "refresh_token": str(refresh),
            "access_token": str(refresh.access_token),
            "user": {
                "id": user.id,
                "username": user.username,
                "email": getattr(user, "email", None),
                "role": role,
                "first_name": user.first_name,
                "last_name": user.last_name,            
                },
        }

class StaffSerializer(serializers.Serializer):
    
    email = serializers.EmailField(required=True)
    username = serializers.CharField(required=True)
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    role = serializers.ChoiceField(choices=RoleChoices.choices, required=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=True)
    date_joined = serializers.DateTimeField(read_only=True)

    
    def validate(self, attrs):
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError("Username already exists")
        if User.objects.filter(email=attrs['email']).exists():
            raise serializers.ValidationError("Email already exists")
        if User.objects.filter(phone_number=attrs.get('phone_number')).exists():
            raise serializers.ValidationError("Phone number already exists")
        return attrs
    
    def create(self, validated_data):
        user = User(
            email=validated_data['email'],
            username=validated_data['username'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            role=validated_data['role'],
            phone_number=validated_data.get('phone_number', '')
        )
        user.set_password(validated_data['password'])
        user.is_staff = True
        user.save()
        return user


class PatientSerializer(serializers.ModelSerializer):
    allergies = serializers.ListField(required=False)

    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "date_of_birth",
            "gender",
            "blood_group",
            "email",
            "phone_number",
            "address",
            "is_active",
            "username",
            "city",
            "state",
            "zip_code",
            "emergency_contact_name",
            "emergency_contact_number",
            "allergies",
            "medical_history",
        ]

    def create(self, validated_data):
        validated_data["role"] = RoleChoices.PATIENT
        return User.objects.create(**validated_data)


class MedicalHistorySerializer(serializers.ModelSerializer):
    recorded_by = UserSerializer(read_only=True)
    patient = UserSerializer(read_only=True)

    class Meta:
        model = MedicalHistory
        fields = [
            "id",
            "patient",
            "diagnosis",
            "symptoms",
            "treatment_plan",
            "date_diagnosed",
            "is_chronic",
            "recorded_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["recorded_by", "patient", "created_at", "updated_at"]
