<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        body { font-family: 'Georgia', serif; }
        .hero-text { font-family: 'ui-sans-serif', system-ui; font-weight: 900; }
    </style>
</head>
<body class="bg-gray-50 max-w-7xl mx-auto p-4 md:p-10">
    <header class="text-center border-b-8 border-black mb-12 pb-4">
        <h1 class="hero-text text-8xl md:text-[10rem] tracking-tighter uppercase leading-none">FACTFLOW</h1>
    </header>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-12">
        {% for item in news %}
        <article class="bg-white border border-gray-200 shadow-sm hover:shadow-md transition-shadow">
            <a href="{{ item['link'] }}" target="_blank">
                <div class="w-full aspect-video bg-gray-200 overflow-hidden">
                    <img src="{{ item['local_image'] or item['image_url'] or 'https://via.placeholder.com/800x450?text=FactFlow' }}" 
                         class="w-full h-full object-cover grayscale hover:grayscale-0 transition-all duration-500"
                         onerror="this.src='https://via.placeholder.com/800x450?text=Image+Not+Found'">
                </div>
                <div class="p-5">
                    <span class="text-red-600 font-bold text-[10px] uppercase tracking-widest">{{ item['source'] }}</span>
                    <h2 class="text-2xl font-bold my-3 leading-tight hover:underline">{{ item['title'] }}</h2>
                    <p class="text-gray-600 text-sm line-clamp-3 leading-relaxed">{{ item['excerpt'] }}</p>
                </div>
            </a>
        </article>
        {% endfor %}
    </div>
</body>
</html>
