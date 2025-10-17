# Part of Odoo. See LICENSE file for full copyright and licensing details.
from __future__ import annotations

from typing import Union
from collections.abc import Sequence


class MarkupData:
    """Utility helpers to build Schema.org structured data dictionaries."""

    @staticmethod
    def _payload(schema_type: str, **fields) -> dict:
        payload = {
            '@context': 'https://schema.org',
            '@type': schema_type,
        }
        for key, value in fields.items():
            if value is None or value is False:
                continue
            if isinstance(value, (list, tuple, set)) and len(value) == 0:
                continue
            payload[key] = value
        return payload

    @classmethod
    def image_object(cls, url: str):
        if not url:
            return False
        return cls._payload('ImageObject', url=url)

    @classmethod
    def organization(cls, *, name: str, url: str | None = None, logo: Union[str, dict] | None = None):
        payload = cls._payload('Organization', name=name)
        if url:
            payload['url'] = url
        if logo:
            payload['logo'] = cls.image_object(logo) if isinstance(logo, str) else logo
        return payload

    @classmethod
    def person(cls, *, name: str, email: str | None = None):
        payload = cls._payload('Person', name=name)
        if email:
            payload['email'] = email
        return payload

    @classmethod
    def blog(cls, *, name: str, url: str, description: str | None = None, image: str | None = None, posts: list | None = None):
        payload = cls._payload('Blog', name=name, url=url)
        if description:
            payload['description'] = description
        if image:
            payload['image'] = image
        if posts:
            payload['blogPost'] = posts
        return payload

    @classmethod
    def blog_posting(
        cls,
        *,
        headline: str,
        url: str,
        main_entity_of_page: str | None = None,
        description: str | None = None,
        article_body: str | None = None,
        image: str | None = None,
        date_published: str | None = None,
        date_modified: str | None = None,
        author: dict | None = None,
        publisher: dict | None = None,
        keywords: str | None = None,
        article_section: str | None = None,
        speakable: dict | None = None,
        id: str | None = None,
        in_language: str | None = None,
        is_part_of: dict | None = None,
        word_count: int | None = None,
    ):
        payload = cls._payload(
            'BlogPosting',
            headline=headline,
            url=url,
            mainEntityOfPage=main_entity_of_page or url,
            description=description,
            articleBody=article_body,
            image=image,
            datePublished=date_published,
            dateModified=date_modified,
            author=author,
            publisher=publisher,
            keywords=keywords,
            articleSection=article_section,
        )
        if speakable:
            payload['speakable'] = speakable
        if id:
            payload['@id'] = id
        if in_language:
            payload['inLanguage'] = in_language
        if is_part_of:
            payload['isPartOf'] = is_part_of
        if word_count:
            payload['wordCount'] = int(word_count)
        return payload

    @classmethod
    def collection_page(cls, *, name: str, url: str, has_part: list | None = None):
        return cls._payload('CollectionPage', name=name, url=url, hasPart=has_part)

    @classmethod
    def list_item(cls, *, position: int, name: str, item: str | None = None):
        if not name:
            return False
        entry = {
            '@type': 'ListItem',
            'position': position,
            'name': name,
        }
        if item:
            entry['item'] = item
        return entry

    @classmethod
    def breadcrumb_list(cls, items: Sequence[tuple[str, str]]):
        elements: list[dict] = []
        for idx, (name, url) in enumerate(items, start=1):
            list_item = cls.list_item(position=idx, name=name, item=url)
            if list_item:
                elements.append(list_item)
        if not elements:
            return False
        return cls._payload('BreadcrumbList', itemListElement=elements)

    @classmethod
    def offer(cls, *, price: float, currency: str):
        return cls._payload('Offer', price=float(price), priceCurrency=currency)

    @classmethod
    def aggregate_rating(cls, *, rating_value: float, review_count: int):
        return cls._payload('AggregateRating', ratingValue=float(rating_value), reviewCount=review_count)

    @classmethod
    def product(
        cls,
        *,
        name: str,
        url: str,
        image: str,
        offers: dict,
        description: str | None = None,
        aggregate_rating: dict | None = None,
        additional_properties: dict | None = None,
    ):
        payload = cls._payload(
            'Product',
            name=name,
            url=url,
            image=image,
            description=description,
            offers=offers,
            aggregateRating=aggregate_rating,
        )
        if additional_properties:
            payload.update(additional_properties)
        return payload

    @classmethod
    def product_group(
        cls,
        *,
        name: str,
        url: str,
        image: str,
        variants: Sequence[dict],
        description: str | None = None,
    ):
        return cls._payload(
            'ProductGroup',
            name=name,
            url=url,
            image=image,
            hasVariant=list(variants),
            description=description,
        )

    @classmethod
    def answer(
        cls,
        *,
        text: str,
        url: str | None = None,
        author: dict | None = None,
        date_published: str | None = None,
        upvote_count: int | None = None,
    ):
        return cls._payload(
            'Answer',
            text=text,
            url=url,
            author=author,
            datePublished=date_published,
            upvoteCount=upvote_count,
        )

    @classmethod
    def question(
        cls,
        *,
        name: str,
        text: str | None = None,
        url: str | None = None,
        author: dict | None = None,
        date_published: str | None = None,
        upvote_count: int | None = None,
        answer_count: int | None = None,
    ):
        return cls._payload(
            'Question',
            name=name,
            text=text,
            url=url,
            author=author,
            datePublished=date_published,
            upvoteCount=upvote_count,
            answerCount=answer_count,
        )

    @classmethod
    def qa_page(
        cls,
        *,
        main_entity: dict,
        questions: Sequence[dict] | None = None,
    ):
        payload = cls._payload('QAPage', mainEntity=main_entity)
        if questions:
            payload['question'] = list(questions)
        return payload

    @classmethod
    def postal_address(
        cls,
        *,
        street_address: str | None = None,
        locality: str | None = None,
        region: str | None = None,
        postal_code: str | None = None,
        country: str | None = None,
    ):
        return cls._payload(
            'PostalAddress',
            streetAddress=street_address,
            addressLocality=locality,
            addressRegion=region,
            postalCode=postal_code,
            addressCountry=country,
        )

    @classmethod
    def place(
        cls,
        *,
        name: str | None = None,
        address: dict | None = None,
    ):
        return cls._payload('Place', name=name, address=address)

    @classmethod
    def aggregate_offer(
        cls,
        *,
        price_currency: str,
        low_price: float | None = None,
        high_price: float | None = None,
        offer_count: int | None = None,
        availability: str | None = None,
        valid_from: str | None = None,
        valid_through: str | None = None,
        url: str | None = None,
    ):
        return cls._payload(
            'AggregateOffer',
            priceCurrency=price_currency,
            lowPrice=float(low_price) if low_price is not None else None,
            highPrice=float(high_price) if high_price is not None else None,
            offerCount=offer_count,
            availability=availability,
            validFrom=valid_from,
            validThrough=valid_through,
            url=url,
        )

    @classmethod
    def event(
        cls,
        *,
        name: str,
        url: str,
        start_date: str,
        end_date: str | None = None,
        description: str | None = None,
        image: str | None = None,
        location: dict | None = None,
        organizer: dict | None = None,
        offers: dict | list[dict] | None = None,
        event_status: str | None = None,
        attendance_mode: str | None = None,
    ):
        return cls._payload(
            'Event',
            name=name,
            url=url,
            description=description,
            image=image,
            startDate=start_date,
            endDate=end_date,
            location=location,
            organizer=organizer,
            offers=offers,
            eventStatus=event_status,
            eventAttendanceMode=attendance_mode,
        )

    @classmethod
    def job_posting(
        cls,
        *,
        title: str,
        description: str | None = None,
        hiring_organization: dict | None = None,
        job_location: dict | list[dict] | None = None,
        employment_type: str | None = None,
        date_posted: str | None = None,
        valid_through: str | None = None,
        direct_apply: bool | None = None,
        applicant_location_requirements: dict | list[dict] | None = None,
        job_location_type: str | None = None,
        base_salary: dict | None = None,
        identifier: dict | None = None,
        url: str | None = None,
    ):
        return cls._payload(
            'JobPosting',
            title=title,
            description=description,
            hiringOrganization=hiring_organization,
            jobLocation=job_location,
            employmentType=employment_type,
            datePosted=date_posted,
            validThrough=valid_through,
            directApply=direct_apply,
            applicantLocationRequirements=applicant_location_requirements,
            jobLocationType=job_location_type,
            baseSalary=base_salary,
            identifier=identifier,
            url=url,
        )
