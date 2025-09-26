from django import forms

class ScraperForm(forms.Form):
    SCRAPE_TYPES = [
        ('gym', 'General Gyms & Fitness Centers'),
        ('crossfit', 'CrossFit Boxes'),
        ('yoga', 'Yoga Studios'),
        ('pilates', 'Pilates Studios'),
        ('martial_arts', 'Martial Arts & Boxing Gyms'),
        ('swimming', 'Swimming Pools & Aquatic Centers'),
        ('all_gyms', 'All Fitness Types'),
        ('startup', 'Startup Companies'),
        ('manufacturing', 'Manufacturing Companies'),
        ('consultant', 'Business Consultants'),
        ('all_business', 'All Business Types'),
        ('electronic_shop', 'Electronic Shops'), 
        ('ebike', 'E-Bike Showrooms'),  
        ('college', 'Colleges'), 
        ('training_institute', 'Training Institutes'),  
        ('salon', 'Salons'),  
        ('boutique', 'Boutiques'), 
        ('custom', 'Custom Category'), 
    ]
    scrape_type = forms.ChoiceField(choices=SCRAPE_TYPES, label="Scrape Type")
    location = forms.CharField(max_length=100, label="Location (e.g., 'Chennai Tamil Nadu')", initial="Chennai Tamil Nadu")
    near_me = forms.BooleanField(required=False, label="Near Me (use approximate current location)")
    max_results = forms.IntegerField(initial=25, min_value=1, max_value=100, label="Max Results")
    custom_term = forms.CharField(max_length=100, required=False, label="Custom Search Term (e.g., 'hospital', 'restaurant')")

class ScraperForm(forms.Form):
    MAIN_CATEGORIES = [
        ('fitness', 'Fitness'),
        ('business', 'Business'),
        ('electronic_shop', 'Electronic Shops'),
        ('ebike', 'E-Bike Showrooms'),
        ('college', 'Colleges'),
        ('training_institute', 'Training Institutes'),
        ('salon', 'Salons'),
        ('boutique', 'Boutiques'),
        ('custom', 'Custom Category'),
    ]

    SUBCATEGORY_CHOICES = {
        'fitness': [
            ('crossfit', 'CrossFit Boxes'),
            ('yoga', 'Yoga Studios'),
            ('pilates', 'Pilates Studios'),
            ('martial_arts', 'Martial Arts & Boxing Gyms'),
            ('swimming', 'Swimming Pools & Aquatic Centers'),
            ('all_gyms', 'All Fitness Types'),
        ],
        'business': [
            ('startup', 'Startup Companies'),
            ('manufacturing', 'Manufacturing Companies'),
            ('consultant', 'Business Consultants'),
            ('all_business', 'All Business Types'),
        ],
        'default': [],
    }

    main_category = forms.ChoiceField(choices=MAIN_CATEGORIES)
    subcategory = forms.ChoiceField(choices=SUBCATEGORY_CHOICES['default'], required=False)
    location = forms.CharField(max_length=100, initial="Chennai Tamil Nadu")
    near_me = forms.BooleanField(required=False)
    max_results = forms.IntegerField(initial=25, min_value=1, max_value=100)
    custom_term = forms.CharField(max_length=100, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'main_category' in self.data:
            main_category = self.data.get('main_category')
            self.fields['subcategory'].choices = ScraperForm.SUBCATEGORY_CHOICES.get(main_category, ScraperForm.SUBCATEGORY_CHOICES['default'])
        elif self.initial.get('main_category'):
            main_category = self.initial.get('main_category')
            self.fields['subcategory'].choices = ScraperForm.SUBCATEGORY_CHOICES.get(main_category, ScraperForm.SUBCATEGORY_CHOICES['default'])

        
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})