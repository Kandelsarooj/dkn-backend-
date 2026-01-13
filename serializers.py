from rest_framework import serializers
from .models import User, Project, Asset, Comment

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'role', 'points', 'level', 'region', 'badges']

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'name', 'code', 'description', 'region']

class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.first_name')
    class Meta:
        model = Comment
        fields = ['id', 'asset', 'author', 'author_name', 'text', 'created_at']

class AssetSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.first_name')
    comments = CommentSerializer(many=True, read_only=True, source='comments_rel')
    class Meta:
        model = Asset
        fields = [
            'id', 'title', 'category', 'industry', 'region', 
            'content', 'author', 'author_name', 'project', 
            'status', 'tags', 'views', 'created_at', 'comments'
        ]
