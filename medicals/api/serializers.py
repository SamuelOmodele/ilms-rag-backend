from rest_framework import serializers
from medicals.models import Consultation, Drug, Vitals, Appointment, Drug, Prescription, LabTest, LabTestRequest, LabOrder

from accounts.api.serializers import UserSerializer

from medicals.models import PrescriptionStatus 
class ConsultationSerializer(serializers.ModelSerializer):
    medical_personnel = UserSerializer(read_only=True)

    class Meta:
        model = Consultation
        fields = [
            "id",
            "medical_personnel",
            "patient",
            "diagnosis",
            "created_at",
        ]
        
    
    def create(self, validated_data):
        validated_data['medical_personnel'] = self.context['request'].user
        return super().create(validated_data)
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['patient'] = UserSerializer(instance.patient).data
        return representation
    

class VitalsSerializer(serializers.ModelSerializer):
    recorded_by = UserSerializer(read_only=True)

    class Meta:
        model = Vitals
        fields = [
            "id",
            "patient",
            "recorded_by",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "temperature",
            "respiratory_rate",
            "spo2",
            "recorded_at",
        ]

    def create(self, validated_data):
        validated_data["recorded_by"] = self.context["request"].user
        return super().create(validated_data)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["patient"] = UserSerializer(instance.patient).data
        return data

class AppointmentSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient",
            "date",
            "time",
            "appointment_type",
            "reason",
            "created_by",
            "created_at",
        ]

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["patient"] = UserSerializer(instance.patient).data
        return data


class AppointmentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["date", "time", "status"]

    def validate_status(self, value):
        if value not in ["scheduled", "rescheduled", "cancelled"]:
            raise serializers.ValidationError("Invalid status for schedule update")
        return value

class DrugSerializer(serializers.ModelSerializer):
    class Meta:
        model = Drug
        fields = [
            "id",
            "name",
            "generic_name",
            "category",
            "batch_number",
            "quantity_in_stock",
            "expiry_date",
            "supplier",
            "price_per_unit",
        ]

class PrescriptionSerializer(serializers.ModelSerializer):
    prescriber = UserSerializer(read_only=True)
    class Meta:
        model = Prescription
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]
    
    def create(self, validated_data):
        validated_data["prescriber"] = self.context["request"].user
        return super().create(validated_data)

class UpdatePrescriptionSerializer(serializers.ModelSerializer):
    prescriber = UserSerializer(read_only=True)
    issued_by = UserSerializer(read_only=True)

    class Meta:
        model = Prescription
        fields = [
            "dosage",
            "frequency",
            "duration",
            "notes",
            "status",
            "prescriber",
            "issued_by"
        ]
        read_only_fields = ["prescriber", "issued_by"]

    def update(self, instance, validated_data):
        # Update allowed fields
        for attr in ["dosage", "frequency", "duration", "notes"]:
            if attr in validated_data:
                setattr(instance, attr, validated_data[attr])

        # Check if status is being updated to DISPENSED
        new_status = validated_data.get("status")
        if new_status:
            instance.status = new_status
            if new_status == PrescriptionStatus.DISPENSED:
                # Save current user as issued_by
                user = self.context["request"].user
                instance.issued_by = user

        instance.save()
        return instance

class DrugStockActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=["increase", "decrease"], write_only=True)
    amount = serializers.IntegerField(write_only=True)

    class Meta:
        model = Drug
        fields = ["quantity_in_stock", "action", "amount"]

    def update(self, instance, validated_data):
        action = validated_data.get("action")
        amount = validated_data.get("amount")

        if amount <= 0:
            raise serializers.ValidationError("Amount must be greater than zero")

        if action == "increase":
            instance.quantity_in_stock += amount

        elif action == "decrease":
            if amount > instance.quantity_in_stock:
                raise serializers.ValidationError("Not enough stock available")
            instance.quantity_in_stock -= amount

        instance.save()
        return instance
    
    def to_representation(self, instance):
        return DrugSerializer(instance).data



class LabOrderSerializer(serializers.ModelSerializer):
    attendant = UserSerializer(read_only=True)
    result_file = serializers.FileField(required=False)

    class Meta:
        model = LabOrder
        fields = [
            "id",
            "request",
            "attendant",
            "status",
            "result_content",
            "result_file",
            "result_uploaded_at",
            "collected_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "attendant",
            "result_uploaded_at",
            "collected_at",
            "updated_at",
        ]
    
    def create(self, validated_data):
        validated_data["attendant"] = self.context["request"].user
        return super().create(validated_data)
    
class LabTestSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTest
        fields = ['id', 'name', 'code', 'description', 'price']
        read_only_fields = ['id']


class LabTestRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTestRequest
        fields = [
            "id",
            "patient",
            "doctor",
            "test",
            "notes",
            "created_at",
            "status",
            "acknowledged_by",
            "acknowledged_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "acknowledged_by",
            "acknowledged_at",
            "doctor",
            "status",
        ]
    
    def create(self, validated_data):
        validated_data["doctor"] = self.context["request"].user
        return super().create(validated_data)
    
    def to_representation(self, instance):
        data = super().to_representation(instance)

        data["patient"] = UserSerializer(instance.patient).data if instance.patient else None
        data["doctor"] = UserSerializer(instance.doctor).data if instance.doctor else None
        data["acknowledged_by"] = (
            UserSerializer(instance.acknowledged_by).data
            if instance.acknowledged_by
            else None
        )
        data["test"] = LabTestSerializer(instance.test).data if instance.test else None
        
        if hasattr(instance, "order"):
            data["lab_order"] = LabOrderSerializer(instance.order).data
        else:
            data["lab_order"] = None

        return data


class LabTestRequestUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTestRequest
        fields = [
            "notes",
            "status"
        ]
        

class LabOrderUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabOrder
        fields = [
            "status",
            "result_content",
            "result_file",
        ]
        read_only_fields = []

    def update(self, instance, validated_data):
        request = self.context["request"]

        if not instance.attendant:
            instance.attendant = request.user

        return super().update(instance, validated_data)