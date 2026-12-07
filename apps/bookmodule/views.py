from django.db.models import F, Q, Count, Sum, Avg, Max, Min
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BookForm
from .models import Book, Address, Publisher


def index(request):
    return render(request, "bookmodule/index.html")


def index2(request, val1=0):
    return HttpResponse("value1 = " + str(val1))


def list_books(request):
    return render(request, 'bookmodule/list_books.html')


def viewbook(request, bookId):
    book1 = {'id': 123, 'title': 'Continuous Delivery', 'author': 'J. Humble and D. Farley'}
    book2 = {'id': 456, 'title': 'Secrets of Reverse Engineering', 'author': 'E. Eilam'}
    targetBook = None
    if book1['id'] == bookId:
        targetBook = book1
    if book2['id'] == bookId:
        targetBook = book2
    return render(request, 'bookmodule/one_book.html', {'book': targetBook})


def aboutus(request):
    return render(request, 'bookmodule/aboutus.html')


def links(request):
    return render(request, 'bookmodule/links.html')


def formatting(request):
    return render(request, 'bookmodule/formatting.html')


def listing(request):
    return render(request, 'bookmodule/listing.html')


def tables(request):
    return render(request, 'bookmodule/tables.html')


def __getBooksList():
    book1 = {'id': 12344321, 'title': 'Continuous Delivery', 'author': 'J.Humble and D. Farley'}
    book2 = {'id': 56788765, 'title': 'Reversing: Secrets of Reverse Engineering', 'author': 'E. Eilam'}
    book3 = {'id': 43211234, 'title': 'The Hundred-Page Machine Learning Book', 'author': 'Andriy Burkov'}
    return [book1, book2, book3]


def search(request):
    if request.method == "POST":
        string = request.POST.get('keyword', '').lower()
        isTitle = request.POST.get('option1')
        isAuthor = request.POST.get('option2')
        books = __getBooksList()
        newBooks = []
        for item in books:
            contained = False
            if isTitle and string in item['title'].lower():
                contained = True
            if not contained and isAuthor and string in item['author'].lower():
                contained = True

            if contained:
                newBooks.append(item)
        return render(request, 'bookmodule/bookList.html', {'books': newBooks})
    return render(request, 'bookmodule/search.html')


def simple_query(request):
    mybooks = Book.objects.filter(title__icontains='and')
    return render(request, 'bookmodule/bookList.html', {'books': mybooks})


def complex_query(request):
    mybooks = Book.objects.filter(author__isnull=False).filter(title__icontains='and').filter(edition__gte=2).exclude(price__lte=100)[:10]
    if len(mybooks) >= 1:
        return render(request, 'bookmodule/bookList.html', {'books': mybooks})
    else:
        return render(request, 'bookmodule/index.html')


def lab8_task1(request):
    books = Book.objects.filter(Q(price__lte=80))
    return render(request, 'bookmodule/lab8/books.html', {'books': books, 'heading': 'Books with a price of 80 or less'})


def lab8_task2(request):
    books = Book.objects.filter(Q(edition__gt=3) & (Q(title__icontains='qu') | Q(author__icontains='qu')))
    return render(request, 'bookmodule/lab8/books.html', {'books': books, 'heading': 'Books with more than three editions and qu in the title or author'})


def lab8_task3(request):
    books = Book.objects.filter(~Q(edition__gt=3) & ~(Q(title__icontains='qu') | Q(author__icontains='qu')))
    return render(request, 'bookmodule/lab8/books.html', {'books': books, 'heading': 'Books with at most three editions and no qu in the title or author'})


def lab8_task4(request):
    books = Book.objects.order_by('title')
    return render(request, 'bookmodule/lab8/books.html', {'books': books, 'heading': 'Books ordered by title'})


def lab8_task5(request):
    stats = Book.objects.aggregate(book_count=Count('id'), total_price=Sum('price'), average_price=Avg('price'), max_price=Max('price'), min_price=Min('price'))
    return render(request, 'bookmodule/lab8/stats.html', {'stats': stats})


def lab8_task7(request):
    cities = Address.objects.annotate(student_count=Count('student')).order_by('city')
    return render(request, 'bookmodule/lab8/cities.html', {'cities': cities})


def lab9_task1(request):
    total_quantity = Book.objects.aggregate(total=Sum('quantity'))['total'] or 1
    books = Book.objects.annotate(availability=F('quantity') * 100.0 / total_quantity)
    return render(request, 'bookmodule/lab9/task1.html', {'books': books, 'total_quantity': total_quantity})


def lab9_task2(request):
    publishers = Publisher.objects.annotate(total_stock=Sum('book__quantity'))
    return render(request, 'bookmodule/lab9/task2.html', {'publishers': publishers})


def lab9_task3(request):
    publisher_books = []
    for publisher in Publisher.objects.all():
        oldest_book = publisher.book_set.order_by('pubdate').first()
        publisher_books.append({'publisher': publisher, 'oldest_book': oldest_book})
    return render(request, 'bookmodule/lab9/task3.html', {'publisher_books': publisher_books})


def lab9_task4(request):
    publishers = Publisher.objects.annotate(average_price=Avg('book__price'), min_price=Min('book__price'), max_price=Max('book__price'))
    return render(request, 'bookmodule/lab9/task4.html', {'publishers': publishers})


def lab9_task5(request):
    publishers = Publisher.objects.annotate(highly_rated=Count('book', filter=Q(book__rating__gte=4)), total_quantity=Sum('book__quantity', filter=Q(book__rating__gte=4)))
    return render(request, 'bookmodule/lab9/task5.html', {'publishers': publishers})


def lab9_task6(request):
    publishers = Publisher.objects.annotate(book_count=Count('book', filter=Q(book__price__gt=50, book__quantity__lt=5, book__quantity__gte=1)))
    return render(request, 'bookmodule/lab9/task6.html', {'publishers': publishers})


def lab10_part1_listbooks(request):
    books = Book.objects.all()
    return render(request, 'bookmodule/lab10/part1/listbooks.html', {'books': books})


def lab10_part1_addbook(request):
    if request.method == 'POST':
        Book.objects.create(title=request.POST.get('title'), author=request.POST.get('author'), price=request.POST.get('price') or 0.0, edition=request.POST.get('edition') or 1)
        return redirect('books.lab10_part1_listbooks')
    return render(request, 'bookmodule/lab10/part1/addbook.html')


def lab10_part1_editbook(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == 'POST':
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.price = request.POST.get('price') or 0.0
        book.edition = request.POST.get('edition') or 1
        book.save()
        return redirect('books.lab10_part1_listbooks')
    return render(request, 'bookmodule/lab10/part1/editbook.html', {'book': book})


def lab10_part1_deletebook(request, id):
    book = get_object_or_404(Book, id=id)
    book.delete()
    return redirect('books.lab10_part1_listbooks')


def lab10_part2_listbooks(request):
    books = Book.objects.all()
    return render(request, 'bookmodule/lab10/part2/listbooks.html', {'books': books})


def lab10_part2_addbook(request):
    form = BookForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('books.lab10_part2_listbooks')
    return render(request, 'bookmodule/lab10/part2/addbook.html', {'form': form})


def lab10_part2_editbook(request, id):
    book = get_object_or_404(Book, id=id)
    form = BookForm(request.POST or None, instance=book)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('books.lab10_part2_listbooks')
    return render(request, 'bookmodule/lab10/part2/editbook.html', {'form': form, 'book': book})


def lab10_part2_deletebook(request, id):
    book = get_object_or_404(Book, id=id)
    book.delete()
    return redirect('books.lab10_part2_listbooks')
