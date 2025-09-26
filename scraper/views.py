from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .forms import ScraperForm
from .gym_scraper import scrape_gym_type, GymScraper
from .business_scraper import scrape_business_type, BusinessScraper
from .electronic_scraper import scrape_electronic_shop, SimplifiedGoogleMapsElectronicShopScraper as ElectronicScraper
from .ebike_scraper import scrape_ebike, SimplifiedGoogleMapsEbikeShowroomScraper as EbikeScraper
from .college_scraper import scrape_college, SimplifiedGoogleMapsCollegeScraper as CollegeScraper
from .training_scraper import scrape_training_institute, SimplifiedGoogleMapsTrainingInstituteScraper as TrainingScraper
from .salon_scraper import scrape_salon, EnhancedGoogleMapsScraper as SalonScraper
from .boutique_scraper import scrape_boutique, SimplifiedGoogleMapsBoutiqueScraper as BoutiqueScraper
from .petrol_bunk_scraper import scrape_petrol_bunk, SimplifiedGoogleMapsPetrolBunkScraper as PetrolBunkScraper
from .general_scraper import scrape_general, SimplifiedGoogleMapsGeneralScraper as GeneralScraper
import os
import json
from django.conf import settings
from django.views.decorators.http import require_POST

FITNESS_TYPES = ['crossfit', 'yoga', 'pilates', 'martial_arts', 'swimming', 'all_gyms']
BUSINESS_TYPES = ['startup', 'manufacturing', 'consultant', 'all_business']

def home(request):
    csv_files = request.session.pop('csv_files', [])
    message = request.session.pop('message', '')
    form_data = request.session.pop('form_data', {})
    results = request.session.pop('results', [])
    progress = request.session.pop('progress', 0)
    
    if request.method == 'POST':
        form = ScraperForm(json.loads(request.body))
        if form.is_valid():
            main_category = form.cleaned_data['main_category']
            subcategory = form.cleaned_data.get('subcategory')
            max_results = form.cleaned_data['max_results']
            location = form.cleaned_data['location']
            custom_term = form.cleaned_data.get('custom_term', '')
            if form.cleaned_data['near_me']:
                location = 'near me'
            
            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
            csv_files = []
            results = []
            
            try:
                if main_category == 'fitness' and subcategory in FITNESS_TYPES:
                    results = scrape_gym_type(subcategory, location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"{subcategory}_{location.replace(' ', '_').replace(',', '').lower()}_gyms.csv")
                        scraper = GymScraper()
                        scraper.save_gym_csv(results, filename, subcategory, location)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} {subcategory} facilities."
                    else:
                        message = f"No {subcategory} facilities found."
                elif main_category == 'business' and subcategory in BUSINESS_TYPES:
                    results = scrape_business_type(subcategory, location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"{subcategory}_{location.replace(' ', '_').replace(',', '').lower()}_businesses.csv")
                        scraper = BusinessScraper()
                        scraper.save_business_csv(results, filename, business_type=subcategory)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} {subcategory} businesses."
                    else:
                        message = f"No {subcategory} businesses found."
                elif main_category == 'electronic_shop':
                    results = scrape_electronic_shop(location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"electronic_shops_{location.replace(' ', '_').replace(',', '').lower()}_shops.csv")
                        scraper = ElectronicScraper()
                        scraper.save_simplified_csv(results, filename)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} electronic shops."
                    else:
                        message = f"No electronic shops found."
                elif main_category == 'ebike':
                    filename = os.path.join(settings.MEDIA_ROOT, f"ebike_showrooms_{location.replace(' ', '_').replace(',', '').lower()}_showrooms.csv")
                    results = scrape_ebike(location, max_results, csv_filename=filename)
                    if results:
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} e-bike showrooms."
                    else:
                        message = f"No e-bike showrooms found."
                elif main_category == 'college':
                    results = scrape_college(location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"colleges_{location.replace(' ', '_').replace(',', '').lower()}_colleges.csv")
                        scraper = CollegeScraper()
                        scraper.save_simplified_csv(results, filename)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} colleges."
                    else:
                        message = f"No colleges found."
                elif main_category == 'training_institute':
                    results = scrape_training_institute(location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"training_institutes_{location.replace(' ', '_').replace(',', '').lower()}_institutes.csv")
                        scraper = TrainingScraper()
                        scraper.save_simplified_csv(results, filename)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} training institutes."
                    else:
                        message = f"No training institutes found."
                elif main_category == 'salon':
                    results = scrape_salon(location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"salons_{location.replace(' ', '_').replace(',', '').lower()}_salons.csv")
                        scraper = SalonScraper()
                        scraper.save_simplified_csv(results, filename)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} salons."
                    else:
                        message = f"No salons found."
                elif main_category == 'boutique':
                    results = scrape_boutique(location, max_results)
                    if results:
                        filename = os.path.join(settings.MEDIA_ROOT, f"boutiques_{location.replace(' ', '_').replace(',', '').lower()}_boutiques.csv")
                        scraper = BoutiqueScraper()
                        scraper.save_simplified_csv(results, filename)
                        csv_files.append('/media/' + os.path.basename(filename))
                        message = f"Scraped {len(results)} boutiques."
                    else:
                        message = f"No boutiques found."
                elif main_category == 'custom':
                    if not custom_term:
                        message = "Please provide a custom search term."
                    else:
                        results = scrape_general(location, custom_term, max_results)
                        if results:
                            filename = os.path.join(settings.MEDIA_ROOT, f"{custom_term.replace(' ', '_')}_{location.replace(' ', '_').replace(',', '').lower()}.csv")
                            scraper = GeneralScraper()
                            scraper.save_simplified_csv(results, filename)
                            csv_files.append('/media/' + os.path.basename(filename))
                            message = f"Scraped {len(results)} results for '{custom_term}'."
                        else:
                            message = f"No results found for '{custom_term}'."
            except Exception as e:
                message = f"Error during scraping: {str(e)}"
            
            request.session['csv_files'] = csv_files
            request.session['message'] = message
            request.session['form_data'] = form.cleaned_data
            request.session['results'] = results
            request.session['is_processing'] = False
            request.session['progress'] = 100 if results else 0
            request.session.modified = True
            return JsonResponse({
                'success': bool(results),
                'message': message,
                'results': results,
                'csv_files': csv_files,
                'message_type': 'info' if results else 'error',
                'is_processing': False,
                'progress': 100 if results else 0
            })
        else:
            errors = dict(form.errors.items())
            return JsonResponse({
                'success': False,
                'message': f"Form invalid. Errors: {json.dumps(errors)}",
                'message_type': 'error',
                'is_processing': False,
                'progress': 0
            })
    else:
        form = ScraperForm(initial=form_data)
    
    return render(request, 'index.html', {
        'form': form,
        'csv_files': csv_files,
        'message': message,
        'message_type': 'info' if message and csv_files else 'error',
        'results': results,
        'is_processing': request.session.get('is_processing', False),
        'progress': progress
    })

@csrf_exempt
def update_custom_search(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        main_category = data.get('main_category')
        subcategory = data.get('subcategory')
        location = data.get('location')
        custom_term = data.get('custom_term', '')
        max_results = int(data.get('max_results', 25))
        near_me = data.get('near_me') == 'on'
        if near_me:
            location = 'near me'

        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
        results = []
        csv_file = None

        try:
            if main_category == 'custom' and custom_term:
                results = scrape_general(location, custom_term, max_results)
                if results:
                    filename = os.path.join(settings.MEDIA_ROOT, f"{custom_term.replace(' ', '_')}_{location.replace(' ', '_').replace(',', '').lower()}.csv")
                    scraper = GeneralScraper()
                    scraper.save_simplified_csv(results, filename)
                    csv_file = f'/media/{os.path.basename(filename)}'
                    message = f"Scraped {len(results)} results for '{custom_term}'."
                else:
                    message = f"No results found for '{custom_term}'."
            elif main_category == 'ebike':
                filename = os.path.join(settings.MEDIA_ROOT, f"ebike_showrooms_{location.replace(' ', '_').replace(',', '').lower()}_showrooms.csv")
                results = scrape_ebike(location, max_results, csv_filename=filename)
                if results:
                    csv_file = f'/media/{os.path.basename(filename)}'
                    message = f"Scraped {len(results)} e-bike showrooms."
                else:
                    message = f"No e-bike showrooms found."
            else:
                return JsonResponse({'success': False, 'message': 'Invalid main category or missing custom term.', 'is_processing': False})
        except Exception as e:
            return JsonResponse({'success': False, 'message': f"Error during scraping: {str(e)}", 'is_processing': False})

        return JsonResponse({
            'success': bool(results),
            'message': message,
            'results': results,
            'csv_file': csv_file,
            'is_processing': False
        })
    
    return JsonResponse({'success': False, 'message': 'Invalid request.', 'is_processing': False})

@require_POST
def update_subcategory_options(request):
    main_category = request.POST.get('main_category')
    subcategory_choices = ScraperForm.SUBCATEGORY_CHOICES.get(main_category, ScraperForm.SUBCATEGORY_CHOICES['default'])
    return JsonResponse({'choices': subcategory_choices})