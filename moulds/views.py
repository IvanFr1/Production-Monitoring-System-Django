from django.contrib.auth.decorators import permission_required
from django.db.models import Q, Count, F, Value
from django.db.models.functions import Coalesce, Trim
from django.shortcuts import get_object_or_404, render

from .models import Mould

# Create your views here.
@permission_required('moulds.view_mould', raise_exception=True)
def mould_list(request):
    search = request.GET.get('q', '').strip()
    selected_owner = request.GET.get('owner')

    fleet = Mould.objects.annotate(owner_label=Trim(Coalesce('owner', Value(''))))
    total = fleet.count()
    owners = list(
        fleet.values('owner_label')
        .annotate(count=Count('pk'))
        .order_by('-count', 'owner_label')
    )

    for owner in owners:
        owner['percentage'] = round(owner['count'] * 100 / total, 1)
        owner['query'] = request.GET.copy()
        owner['query']['owner'] = owner['owner_label']
        owner['url_query'] = owner['query'].urlencode()


    moulds = fleet.annotate(
        closed_cavities=F('cavities_total') - F('cavities_active'),
    )
    if selected_owner is not None:
        moulds = moulds.filter(owner_label=selected_owner)
    if search:
        moulds = moulds.filter(Q(number__icontains=search) | Q(name__icontains=search))

    return render(
        request,
        'moulds/mould_list.html',
        {
            'total': total,
            'owners': owners,
            'moulds': moulds.order_by('number'),
            'search': search,
            'selected_owner': selected_owner,
        },
    )

@permission_required('moulds.view_mould', raise_exception=True)
def mould_detail(request, pk):
    mould = get_object_or_404(Mould, pk=pk)
    return render(
        request,
        'moulds/mould_detail.html',
        {
            'mould': mould,
            'recorded_closures': mould.total_closures - mould.initial_closures,
        },
    )
