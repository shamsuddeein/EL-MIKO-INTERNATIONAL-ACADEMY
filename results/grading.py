from academics.models import GradeBoundary, GradeRemark


def grade_for_total(total: int):
    boundary = GradeBoundary.objects.filter(min_score__lte=total, max_score__gte=total).first()
    if not boundary:
        return "", ""
    remark_obj = GradeRemark.objects.filter(grade_letter=boundary.grade_letter).first()
    return boundary.grade_letter, (remark_obj.remark if remark_obj else "")
