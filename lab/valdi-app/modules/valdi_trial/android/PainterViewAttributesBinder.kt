package com.wtpacs.valditrial

import android.content.Context
import com.snap.valdi.attributes.AttributesBinder
import com.snap.valdi.attributes.AttributesBindingContext
import com.snap.valdi.attributes.RegisterAttributesBinder
import com.snap.valdi.attributes.impl.animations.ValdiAnimator

@RegisterAttributesBinder
class PainterViewAttributesBinder(private val context: Context) : AttributesBinder<PainterView> {
    override val viewClass: Class<PainterView>
        get() = PainterView::class.java

    override fun bindAttributes(attributesBindingContext: AttributesBindingContext<PainterView>) {
        attributesBindingContext.bindIntAttribute(
            "slice", false,
            { view: PainterView, value: Int, _: ValdiAnimator? -> view.slice = value },
            { view: PainterView, _: ValdiAnimator? -> view.slice = 0 },
        )
        attributesBindingContext.bindBooleanAttribute(
            "landscape", false,
            { view: PainterView, value: Boolean, _: ValdiAnimator? -> view.landscape = value },
            { view: PainterView, _: ValdiAnimator? -> view.landscape = false },
        )
    }
}
