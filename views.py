
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import User, Project, Asset, Comment
from .serializers import (
    UserSerializer, ProjectSerializer, AssetSerializer, CommentSerializer
)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login_mock(self, request):
        email = request.data.get('email')
        user = User.objects.filter(email__iexact=email).first()
        if user:
            return Response({'user': UserSerializer(user).data, 'token': 'mock-token'})
        return Response({'error': 'User not found'}, status=404)

class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all().order_by('-created_at')
    serializer_class = AssetSerializer

    # --- LOGIC PART 1: KNOWLEDGE UPLOAD ---
    def perform_create(self, serializer):
        """
        When a consultant uploads a new knowledge asset, 
        we save it and award initial 'Contribution' points.
        """
        asset = serializer.save()
        
        # Award initial upload points (15 points)
        author = asset.author
        author.points += 15
        author.save() # User.save() automatically updates level

    # --- LOGIC PART 2: KNOWLEDGE APPROVAL & REVIEW ---
    @action(detail=True, methods=['post'])
    def review(self, request, pk=None):
        """
        Endpoint for Knowledge Champions to approve, reject, or 
        elevate an asset to 'Canonical' status.
        """
        asset = self.get_object()
        new_status = request.data.get('status') # APPROVED, REJECTED, or CANONICAL
        feedback = request.data.get('feedback', '')
        
        # Update Asset Metadata
        asset.status = new_status
        asset.save()
        
        # Award 'Expertise' points based on the quality of the contribution
        author = asset.author
        points_to_add = 0
        
        if new_status == 'CANONICAL':
            points_to_add = 50  # Global standard achievement
        elif new_status == 'APPROVED':
            points_to_add = 20  # Verified knowledge contribution
            
        if points_to_add > 0:
            author.points += points_to_add
            author.save()
            
        return Response({
            'status': f'Asset status updated to {new_status}',
            'points_awarded': points_to_add,
            'author_total_points': author.points
        }, status=status.HTTP_200_OK)

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer

class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
