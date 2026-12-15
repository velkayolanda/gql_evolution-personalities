from __future__ import annotations

import uuid
import pytest
from tests.support.asserts import assert_insert, assert_update, assert_delete, assert_same
from tests.support.explicit_fixtures import explicit_permission_response


async def personal_data_insert(SchemaExecutor, CreateMutation, variables):
    query = CreateMutation("personalDataInsert")
    return await SchemaExecutor(query=query, variable_values=variables)


async def education_insert(SchemaExecutor, CreateMutation, variables):
    query = CreateMutation("educationInsert")
    return await SchemaExecutor(query=query, variable_values=variables)


async def education_update(SchemaExecutor, CreateMutation, variables):
    query = CreateMutation("educationUpdate")
    return await SchemaExecutor(query=query, variable_values=variables)


async def education_delete(SchemaExecutor, CreateMutation, variables):
    query = CreateMutation("educationDelete")
    return await SchemaExecutor(query=query, variable_values=variables)


async def _create_personal_data(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride):
    RolePermissionSchemaExtensionOverride.set_response(explicit_permission_response("administrátor"))
    pd_result = await personal_data_insert(
        SchemaExecutor, CreateMutation, {"userId": str(uuid.uuid4()), "rbacobjectId": str(uuid.uuid4()), "citizenship": "CZ"}
    )
    return assert_insert(pd_result)


@pytest.mark.asyncio
async def test_education_insert(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride):
    pd = await _create_personal_data(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride)
    education = {
        "personalityId": pd["id"],
        "institutionName": "Test University",
        "degree": "Bc.",
    }
    result = await education_insert(SchemaExecutor, CreateMutation, education)
    assert_insert(result)


@pytest.mark.asyncio
async def test_education_update(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride):
    pd = await _create_personal_data(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride)
    education = {
        "personalityId": pd["id"],
        "institutionName": "Test University",
        "degree": "Bc.",
    }
    delta = {"degree": "Mgr."}

    result = await education_insert(SchemaExecutor, CreateMutation, education)
    inserted = assert_insert(result)

    payload = {**education, **inserted, **delta}
    result = await education_update(SchemaExecutor, CreateMutation, payload)
    updated = assert_update(result)
    assert_same(delta, updated)


@pytest.mark.asyncio
async def test_education_delete(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride):
    pd = await _create_personal_data(SchemaExecutor, CreateMutation, RolePermissionSchemaExtensionOverride)
    education = {
        "personalityId": pd["id"],
        "institutionName": "Test University",
        "degree": "Bc.",
    }
    result = await education_insert(SchemaExecutor, CreateMutation, education)
    inserted = assert_insert(result)

    payload = {**education, **inserted}
    result = await education_delete(SchemaExecutor, CreateMutation, payload)
    assert_delete(result)
