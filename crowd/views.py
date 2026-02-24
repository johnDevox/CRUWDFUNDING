import uuid
from django.shortcuts import render ,redirect ,get_object_or_404
from .models import CustomUser , Campagne 
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login ,logout
from django.core.paginator import Paginator
from django.conf import settings

#payement
import requests
# filepath: /path/to/your/views.py
import stripe
from django.views.decorators.csrf import csrf_exempt

# Configurez votre clé secrète Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

# Create your views here.
def home(request):
   if request.method =='POST':
     # recherche
        query = request.POST.get('recherche', '')
        if query:
            all = Campagne.objects.filter(
                Q(titre__icontains=query) |
                Q(type_campagne__icontains=query) |
                Q(finance__icontains=query)
            )
        context = {'all': all}
        return render(request, 'crowd/tout.html',context)
   else:
        all_pub = Campagne.objects.all()
            # Pagination : 3 campagnes par page
        paginator = Paginator(all_pub, 3)
        page_number = request.GET.get('page')
        all = paginator.get_page(page_number)
        context={'all': all,'range_list': range(3)}
        return render(request, 'crowd/home.html',context)

#vue d'authentification
def Login(request):
    if request.method == 'POST':
        email = request.POST.get('nom')
        password = request.POST.get('password')
        if email and password :
             user = authenticate(request,username=email, password=password)
             if user is not None :
                 login(request, user)
                 if user.is_superuser:
                    return redirect('admin_user')  # Redirige vers l'admin pour un superutilisateur
             return redirect('/tableauDord/')
        else:
            messages.error(request, 'Email ou mot de passe incorrect')
    return render(request, 'registration/login.html')  
 
#stocker les user dans a base de donnees
def inscrire(request):
    if request.method =="POST":   
            nom = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            img = request.FILES.get('image')
            #verification des champs non remplis
            if not nom or not email or not password:
                messages.error(request, 'Tous les champs sont obligatoires !')
                return render(request, 'crowd/inscrire.html')
            try:
            # Création de l'utilisateur
                user = CustomUser.objects.create_user(
                    username=nom, 
                    email=email, 
                    password=password,
                    img=img  # Si votre modèle CustomUser a un champ "img"
                )
                user.save()
                # Connectez automatiquement l'utilisateur après l'inscription
                login(request, user)    
                # Redirection après inscription réussie
                messages.success(request, 'Inscription réussie !')
                return redirect('tableauDord')  # Assurez-vous que "tableauDord" est une URL valide
            except Exception as e:
                # Gestion des erreurs
                messages.error(request, f"Une erreur est survenue : {e}")
                return render(request, 'crowd/inscrire.html')

    return render(request, 'crowd/inscrire.html')


def campagne(request,all_id):
    description =Campagne.objects.filter(id=all_id)
    return render(request, 'crowd/campagne.html',context={'description':description})
@login_required
def creerCampagne(request):
    if request.method =='POST':
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        finance = request.POST.get('finance')
        date_fin = request.POST.get('date_fin')
        radio =request.POST.get("Radio")
        image = request.FILES.get('image')
        if titre and description and finance and date_fin and image:
            campagne = Campagne(titre=titre,description=description,finance=finance,date_fin=date_fin,
                                type_campagne=radio, image=image, userE=request.user  )# user_id=request.user cle etranger Assigner l'utilisateur connecté
            campagne.save()
            if campagne:
               return redirect('tableauDord')
            else:
                messages.error(request, 'Une erreur est survenue lors de la création de la campagne')  # Affiche message d'erreur si création échouée
        else:
            messages.error(request,'veuillez remplire tous les champs')  # Affiche message d'erreur si champs non remplis

    return render(request, 'crowd/creerCampagne.html')

#decoonnection user
@login_required
def Deconnexion(request):
    logout(request)
    return redirect('login')
      
#page utilisateur
def tableauDord(request):
    # Vérification de l'authentification de l'utilisateur
    if not request.user.is_authenticated:
        return redirect('login')  # Redirige les utilisateurs non connectés

    # Filtrer les campagnes créées par l'utilisateur connecté
    campagne_list = Campagne.objects.filter(userE=request.user).order_by('id')  

    # Pagination : 10 campagnes par page
    paginator = Paginator(campagne_list, 10)
    page_number = request.GET.get('page')
    campagne = paginator.get_page(page_number)

    # Compter les campagnes actives de l'utilisateur connecté
    campActive = campagne_list.count()

    context = {
        'campagne': campagne,
        'campActive': campActive,
    }
    return render(request, 'crowd/tableauDord.html', context)
@login_required
def admin_user(request):
    users = CustomUser.objects.all() 
    #compter tout les user de la bd 
    total_users = CustomUser.objects.count() - 1
    #campage actif
    campagne_actif = Campagne.objects.filter(statut='active').count()
    campagne = Campagne.objects.all()
    return render(request, 'crowd/admin.html',{'users':users , 'campagnes':campagne ,'total_users':total_users,
                                               'campagne_actif':campagne_actif})


def payement(request):
        return render(request, 'crowd/payement.html')


def Tout(request):
    all= Campagne.objects.all()
    return render(request, 'crowd/tout.html',context={'all':all})
#bloquer un utilisateur par ladmin
def block_user(request, users_id):
    if not request.user.is_superuser:
        return redirect('home')

    user = get_object_or_404(CustomUser, id=users_id)
    user.is_blocked = True
    user.save()
    user.is_Statut = 'bloquer'
    user.save()
    return redirect('admin_user')
#debloquer un utilisateur par ladmin

def unblock_user(request, users_id):
    if not request.user.is_superuser:
        return redirect('home')
    #recuper luser ou renvoyer une erreur 404 si luser nexiste pas
    user = get_object_or_404(CustomUser, id=users_id)
    user.is_blocked = False
    user.save()
    user.is_Statut = 'Active'
    user.save()
    return redirect('admin_user')
#informer user bloquer

def blocInfo(request):
    return render(request, 'crowd/info.html')


# vue de sprimer une camagne par ladmin et luser
def delete(request , campagnes_id ):
    if not request.user.is_superuser :
        return redirect('home')
     
    campagneS = get_object_or_404(Campagne,id=campagnes_id)
    campagneS.delete()
    messages.success(request, 'campagne supprimer avec succes')
    return redirect('admin_user')


#delect par user
def delete_user(request , campagne_id ):
    if  not request.user.is_authenticated:
        return redirect('home')
     
    campagneS = get_object_or_404(Campagne,id=campagne_id)
    campagneS.delete()
    messages.success(request, 'campagne supprimer avec succes')
    return redirect('tableauDord')
        

#modifier une campagne par luser
def Modifier(request , campagnes_id):
    if not request.user.is_authenticated:
        return redirect('login')
    
    campagne_modif = get_object_or_404(Campagne, id = campagnes_id )
    
    if request.method == 'POST':
        # Récupérer les données du formulaire
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        finance = request.POST.get('finance')
        date_fin = request.POST.get('date_fin')
        type_campagne = request.POST.get('radio')
        image = request.FILES.get('image')

        # Mettre à jour l'objet
        campagne_modif.titre = titre
        campagne_modif.description = description
        campagne_modif.finance = finance
        campagne_modif.date_fin = date_fin
        campagne_modif.type_campagne = type_campagne
        campagne_modif.image = image
        # Sauvegarder les modifications
        campagne_modif.save()

        # Rediriger vers la liste des éléments après modification
        return redirect('tableauDord')

    # Passer les données de la personne au template pour pré-remplir le formulaire
    return render(request, 'crowd/modifier.html', {'campagne_modif': campagne_modif})




@csrf_exempt
def create_checkout_session(request):
    if request.method == 'POST':
        try:
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': 'T-shirt',
                        },
                        'unit_amount': 2000,
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=settings.YOUR_DOMAIN + '/success/',
                cancel_url=settings.YOUR_DOMAIN + '/cancel/',
            )
            return redirect(session.url, code=303)
        except Exception as e:
            return str(e)
    return render(request, 'checkout.html')
def pay_with_orange_money(amount, phone_number):
    url = 'https://api.orange.com/orange-money-webpay/dev/v1/pay'
    headers = {
        'Authorization': 'Bearer your_access_token',
        'Content-Type': 'application/json',
    }
    data = {
        'merchant_key': 'your_merchant_key',
        'currency': 'XOF',
        'order_id': 'order_id',
        'amount': amount,
        'return_url': 'http://yourdomain.com/return',
        'cancel_url': 'http://yourdomain.com/cancel',
        'notif_url': 'http://yourdomain.com/notify',
        'lang': 'fr',
        'reference': 'reference',
        'customer_email': 'customer_email',
        'customer_phone_number': phone_number,
    }
    response = requests.post(url, headers=headers, json=data)
    return response.json()

def pay_with_mtn_money(amount, phone_number):
    url = 'https://api.mtn.com/mtn-money-webpay/dev/v1/pay'
    headers = {
        'Authorization': 'Bearer your_access_token',
        'Content-Type': 'application/json',
    }
    data = {
        'merchant_key': 'your_merchant_key',
        'currency': 'XOF',
        'order_id': 'order_id',
        'amount': amount,
        'return_url': 'http://yourdomain.com/return',
        'cancel_url': 'http://yourdomain.com/cancel',
        'notif_url': 'http://yourdomain.com/notify',
        'lang': 'fr',
        'reference': 'reference',
        'customer_email': 'customer_email',
        'customer_phone_number': phone_number,
    }
    response = requests.post(url, headers=headers, json=data)
    return response.json()